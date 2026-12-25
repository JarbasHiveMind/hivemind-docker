#!/usr/bin/env python3
"""Compare the tables and commands of the pages with the files they describe.

Run: python3 docs/check_examples.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []
counts = {}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def code(path):
    """A file without its full-line comments."""
    return "\n".join(l for l in read(path).splitlines() if not l.lstrip().startswith("#"))


def table(page, header):
    """Rows of the table whose first header cells are ``header``, as lists of cells."""
    lines = read(page).splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and cells[:len(header)] == header:
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    return rows
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table {header}")
    return []


def ticked(cell):
    return re.findall(r"`([^`]*)`", cell)


def same(what, documented, actual):
    counts[what] = len(actual)
    if documented != actual:
        for key in sorted(set(documented) | set(actual), key=str):
            d = documented.get(key) if isinstance(documented, dict) else key in documented
            a = actual.get(key) if isinstance(actual, dict) else key in actual
            if d != a:
                errors.append(f"{what}: {key}: page={d!r} source={a!r}")


# compose variables
VAR = re.compile(r"\$\{([A-Za-z_]\w*)(?::?-([^}]*))?\}|\$([A-Za-z_]\w*)")
actual = {}
for path in sorted((ROOT / "compose").glob("docker-compose*.yml")):
    short = path.name.split(".")[1]
    short = "server" if short == "yml" else short
    for name, default, bare in VAR.findall(code(path.relative_to(ROOT))):
        entry = actual.setdefault(name or bare, [set(), "none"])
        entry[0].add(short)
        if default:
            entry[1] = default
documented = {}
for var, files, default, _ in table("docs/configuration.md", ["Variable", "Files", "Default"]):
    documented[ticked(var)[0]] = [set(files.split(", ")), ticked(default)[0] if ticked(default) else default]
same("compose variables", documented, actual)

# images, bake targets and exposed ports
hcl = read("docker-bake.hcl")
actual = {}
for target, body in re.findall(r'^target "([\w-]+)" \{(.*?)^\}', hcl, re.S | re.M):
    image = re.search(r'tags\("([\w-]+)"\)', body)
    if image:
        context = re.search(r'context\s*=\s*"([\w-]+)"', body).group(1)
        port = re.search(r"^EXPOSE (\d+)", read(f"{context}/Dockerfile"), re.M)
        actual[image.group(1)] = (target, port.group(1) if port else "none")
documented = {ticked(r[0])[0]: (ticked(r[1])[0], r[3]) for r in table("docs/images.md", ["Image", "Bake target"])}
same("images", documented, actual)

# bake groups
actual = {g: re.findall(r'"([\w-]+)"', t)
          for g, t in re.findall(r'^group "(\w+)"\s*\{ targets = \[(.*?)\] \}', hcl, re.M)}
documented = {ticked(r[0])[0]: ticked(r[1]) for r in table("docs/build.md", ["Group", "Targets"])}
same("bake groups", documented, actual)

# bake.sh flags
bake = read("scripts/bake.sh")
parser = bake.split("# Parse flags", 1)[1].split("esac", 1)[0]
actual = {f for case in re.findall(r"^\s*(-[\w|-]+)\)", parser, re.M) for f in case.split("|")}
documented = {f for r in table("docs/build.md", ["Flag", "Effect"]) for f in ticked(r[0])}
same("bake.sh flags", documented, actual)

# build variables
sh = dict(re.findall(r'^(\w+)="\$\{\1:-(.*?)\}"', bake, re.M))
hv = dict(re.findall(r'^variable "(\w+)"\s*\{ default = "(.*?)" \}', hcl, re.M))


def shown(value):
    if value is None:
        return "not a variable"
    if value == "$TAG":
        return "the value of TAG"
    return value or "empty"


names = (set(sh) | set(hv)) - {"BUILD_DATE", "GIT_SHA"}
actual = {n: (shown(sh.get(n)), shown(hv.get(n))) for n in names}
documented = {ticked(r[0])[0]: (r[1].replace("`", ""), r[2].replace("`", ""))
              for r in table("docs/build.md", ["Variable", "`scripts/bake.sh`"])}
same("build variables", documented, actual)

# self-host profiles, host ports and variables
compose = code("selfhost/docker-compose.yml")
services = dict(re.findall(r"^  ([\w-]+):\n((?:(?:    .*)?\n)+)", compose.split("\nservices:\n", 1)[1] + "\n", re.M))
actual = {}
ports = {}
for name, body in services.items():
    for profile in re.findall(r'"([\w-]+)"', re.search(r"profiles: \[(.*?)\]", body).group(1)):
        actual.setdefault(profile, set()).add(name)
    for address in re.findall(r'- "(127\.0\.0\.1:\d+):\d+"', body):
        ports[name] = address
# the table lists each bridge profile without the server service, which is named "hub"
actual = {p: s - {"hub"} for p, s in actual.items() if p not in ("hub", "media-player")}
documented = {ticked(r[0])[0]: set(ticked(r[1]))
              for r in table("docs/selfhost.md", ["Profile", "Services beside the server"])}
same("self-host profiles", documented, actual)
documented = {ticked(r[0])[0]: ticked(r[1])[0] for r in table("docs/selfhost.md", ["Service", "Host address"])}
same("self-host ports", documented, ports)
actual = {}
for name, default, _ in VAR.findall(compose):
    actual[name] = default or "empty"
documented = {ticked(r[0])[0]: (ticked(r[1])[0] if ticked(r[1]) else r[1])
              for r in table("docs/selfhost.md", ["Variable", "Default"])}
same("self-host variables", documented, actual)

# workflow names and schedules
actual = {}
for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
    text = code(path.relative_to(ROOT))
    name = re.search(r"^name: (.*)$", text, re.M).group(1)
    actual[name] = set(re.findall(r'- cron: "(.*?)"', text))
documented = {ticked(r[0])[0]: {c for c in ticked(r[1]) if re.match(r"[\d*]+ ", c)}
              for r in table("docs/images.md", ["Workflow", "Runs"])}
same("workflows", documented, actual)

# commands: compose files, container names, service names, message types, repository paths
containers = set()
service_names = set()
for path in (ROOT / "compose").glob("docker-compose*.yml"):
    text = code(path.relative_to(ROOT))
    containers |= set(re.findall(r"container_name: (\w+)", text))
    service_names |= set(re.findall(r"^  (hivemind_\w+):", text, re.M))
hub_init = read("selfhost/bootstrap/hub-init.sh")
checked = 0
for page in PAGES:
    text = page.read_text(encoding="utf-8")
    rel = page.relative_to(ROOT)
    blocks = "\n".join(re.findall(r"^ *```(?:bash|yaml)\n(.*?)^ *```", text, re.S | re.M))
    blocks = blocks.replace("\\\n", " ")
    for name in re.findall(r"docker (?:exec(?: -it)?|restart) (\w+)", blocks):
        checked += 1
        if name not in containers:
            errors.append(f"{rel}: no container {name}")
    for name in re.findall(r"^  (hivemind_\w+):", blocks, re.M):
        checked += 1
        if name not in service_names:
            errors.append(f"{rel}: no service {name}")
    # files that a page tells the reader to create
    created = set(re.findall(r"write this file as `([^`]+)`", text, re.I)) | {"compose/.env"}
    for name in re.findall(r"-f (compose/[\w.-]+)", blocks):
        checked += 1
        if name not in created and not (ROOT / name).is_file():
            errors.append(f"{rel}: no file {name}")
    for profile, rest in re.findall(r"--profile ([\w-]+)([^\n]*)", blocks):
        checked += 1
        used = re.search(r"(?:exec|--entrypoint [\w-]+) ([\w-]+)", rest)
        if f'"{profile}"' not in compose:
            errors.append(f"{rel}: no profile {profile}")
        elif used and used.group(1) not in services:
            errors.append(f"{rel}: no service {used.group(1)}")
    for kind in re.findall(r"(?:--allow|allow-msg) (\S+)", blocks):
        checked += 1
        if kind not in hub_init:
            errors.append(f"{rel}: hub-init.sh does not know the type {kind}")
    for name in re.findall(r"`((?:compose|scripts|selfhost|listener|satellite|\.github)/[\w./-]*)`", text):
        checked += 1
        if name not in created and not (ROOT / name).exists():
            errors.append(f"{rel}: no path {name}")
counts["commands and paths"] = checked

for what, number in counts.items():
    print(f"compared {what}: {number}")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
