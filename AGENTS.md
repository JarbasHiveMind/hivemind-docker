# AGENTS.md — `hivemind-docker`

Guidance for AI coding agents (and humans) working in this repository. Read it
fully before making changes. It encodes conventions that are not obvious from the
code and that, if ignored, produce work that will be rejected.

## Repo

Docker build and compose definitions for self-hosting a HiveMind stack: a
`base`/`sound-base` image pair, a `cli` image, a `listener` image (runs
`hivemind-core listen`), and a `satellite` image (runs `hivemind-voice-sat`),
plus a `docker-compose.yml` under `compose/` that wires a voice satellite
container to a running HiveMind hub over the network. There is no application
source code here — the repo IS the infra: Dockerfiles, requirements pins, and
one compose file. Part of the [HiveMind](https://github.com/JarbasHiveMind)
ecosystem — a protocol for connecting satellite devices to a hub running
[OpenVoiceOS](https://github.com/OpenVoiceOS). The hub is
[HiveMind-core](https://github.com/JarbasHiveMind/HiveMind-core); the voice
satellite client is
[HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat);
the wire protocol and specs live in the architecture docs.

## Layout / build / test

- `base/Dockerfile` — digest-pinned `python:3.13-slim-trixie` (one `PYTHON_IMAGE`
  arg feeds FROM and the `base.name` label) + a `hivemind` user venv with a
  pinned static `uv`; parent image for everything else.
- `sound-base/Dockerfile` — adds PulseAudio/PipeWire/ALSA tooling on top of
  `base`, for audio-capable images.
- `cli/Dockerfile` + `cli/files/requirements.txt` — installs `hivemind-cli`
  and `hivemind-core` from PyPI; entrypoint is `sleep infinity` (exec into it).
- `listener/Dockerfile` + `listener/files/requirements.txt` — installs
  `hivemind-core` and its protocol stack from PyPI; the entrypoint execs
  `hivemind-core listen` and the image healthchecks its own websocket
  handshake on `${HIVEMIND_PORT:-5678}`.
- `satellite/Dockerfile` + `satellite/files/{requirements.txt,entrypoint.sh}`
  — built on `sound-base`; installs `HiveMind-voice-sat` and OVOS
  audio/STT/TTS/VAD/wake-word plugins; the entrypoint script installs any
  extra packages listed in a mounted `satellite.list`, detects PulseAudio vs
  PipeWire, and execs `hivemind-voice-sat` with credentials from environment
  variables.
- `compose/` — one compose file per deployment: the hub
  (`docker-compose.yml`: listener + cli), the voice satellite
  (`docker-compose.satellite.yml`, pointed at a hub via
  `VOICE_SAT_HOST`/`VOICE_SAT_PORT`), and the chatroom / webchat / matrix-bot
  bridges. `.env-example` documents every variable with placeholders.
- CI lives in `.github/workflows/`: `pull-request.yml` dry-builds the images a
  PR touches, `on-push.yml` publishes, for every channel, what changed
  since the last commit that workflow actually published - not what the merge
  itself changed, because a cancelled run's work would otherwise be skipped for
  good rather than retried, `on-constraints.yml` (hourly) rebuilds images whose pinned packages
  moved in ovos-releases, `scheduled-rebuild.yml` rebuilds each channel weekly,
  and `record-state.yml` writes the `build-state` branch. They are thin callers
  of OpenVoiceOS/ovos-docker's reusable `build-images.yml` (pinned to a
  release tag) with the vendored `scripts/affected.py`, `scripts/ci/smoke.sh`
  and `scripts/ci/record-state.py`. `pull-request.yml` also runs
  `scripts/contract.py` (the declaration in `contract.yml` against `compose/`)
  and `scripts/test_contract.py` (fixtures for how that scan reads a compose
  file); run both with `python3` and nothing but PyYAML installed. Deeper
  validation still means building the affected image locally via
  `scripts/bake.sh`.
- Each Dockerfile takes `ARG TAG=alpha` (which base-image tag to build from),
  `ARG CHANNEL` + `ARG OVOS_RELEASES_REF` (which
  `constraints-<channel>.txt` from OpenVoiceOS/ovos-releases pins the
  installs) and `ARG UV_PRERELEASE` (uv prerelease policy; `allow` on the
  alpha channel). Bake's `contexts` wire the base images, so build through
  `docker buildx bake` / `scripts/bake.sh`, not `docker build`.

- The hub's listener and cli both mount `HIVEMIND_CONFIG_FOLDER` at
  `~/.config/hivemind-core` (`server.json`) and `HIVEMIND_SHARE_FOLDER` at
  `~/.local/share/hivemind-core` (the client database). Without both mounts on
  both services, paired clients are lost when a container is recreated and
  `hivemind-core` commands run in the cli act on data the hub never reads. The cli image
  installs the same database backends as the listener, for the same reason.

## Working agreement (org-wide law)

- **Git identity is always** `JarbasAi <jarbasai@mailfence.com>`. Never set a
  per-repo override.
- **Never push `dev` or `master`.** Work on a feature branch and open a
  **draft** PR into `dev`. A human merges. You do not merge your own PRs.
- **Never merge or modify `Release X → master` PRs.** They are the maintainer's
  stable-release mechanism, generated by automation.
- **One commit per PR** (squash before pushing). Conventional commits; `feat:`
  only for a user-visible new capability. `fix:`, `docs:`, `chore:`, `ci:`
  otherwise.
- **Disclose AI authorship.** Every PR/issue/comment an agent writes carries, at
  the top: `> 🤖 Auto-generated by <model> via Claude Code — NOT human-reviewed.
  Verify before acting.` PR bodies are plain human prose (3–6 short paragraphs),
  no tables or section-symbol spray.
- **Never edit someone else's** issue, PR description, or comment. Add a comment
  instead; on your own PRs, edit the body rather than piling on comments.
- Keep durable text (README, docs, PR bodies, comments) timeless and standalone:
  no dates, no "currently/now/new", no meta-commentary about the edit itself.
- No scratch files, committed virtualenvs, `__pycache__`, `.pyc`, `.egg-info`,
  or build artifacts in a PR. `git show --stat` shows only intended files.
- **Keeping this AGENTS.md current is a quality gate.** Any PR that changes this
  repo's conventions, build/test commands, dependencies, entry points, or
  observable behavior updates AGENTS.md in the same PR. A stale AGENTS.md is a
  review-blocking defect, the same tier as a failing test.

## Dependencies

- **Versions come from the channel constraints file**, not from manual pins:
  every install runs `uv pip install -c /tmp/constraints.txt` against
  `constraints-<channel>.txt` from OpenVoiceOS/ovos-releases, the resolved,
  mutually-consistent set for that channel. `files/requirements.txt` lists
  bare package names (what the image contains); add a floor or pin there only
  when a specific released version is genuinely broken, with a one-line
  comment saying which and why (see matrix-bot).
- Image requirements cap `bitstring<5` because the stable HiveMind client
  0.4.4 imports the removed `BitStream` API. Remove this compatibility cap
  only once every channel uses a client with bitstring 5 support. The runtime
  smoke test imports HiveMind serialization to catch API incompatibilities
  that dependency metadata checks cannot detect.
- **No lockfiles.** Prerelease policy is the `UV_PRERELEASE` build arg
  (`allow` on alpha); prefer `uv` over bare `pip` in any RUN step you touch.
- Apache-2.0. Do not add GPL/AGPL dependencies.

## Tests

- The only automated tests are `scripts/test_contract.py`, which covers how the
  contract scan reads a compose file, and `scripts/contract.py` itself, which
  fails when `contract.yml` and `compose/` disagree. Both run on every PR and
  both need nothing but PyYAML, so run them before pushing a change under
  `compose/` or `scripts/`. No other automated tests exist. CI does dry-build
  the images a PR touches, which proves they build and nothing beyond that, so
  testing an image change still means running the image, and testing a compose
  change means actually running `docker compose up` against a reachable hub and
  confirming the satellite connects and stays connected.
- Adversarial by default: if you fix a broken build or a broken entrypoint,
  reproduce the failure first (build/run before the fix, watch it fail) before
  claiming the fix works.
- CI green is permission to review, not to merge. A non-trivial change gets an
  adversarial review before it lands.

## Repo-specific rules

- **`compose/` is a published interface, and `contract.yml` is the declaration
  of it.** ovos-installer clones this repository at a release tag and runs these
  compose files, so the compose file names, the container names it execs into,
  the environment variables the compose reads and the images it pulls are all
  things another project depends on. Renaming or removing any of them breaks an
  install far from the change that caused it. `scripts/contract.py --write`
  regenerates the declaration after editing `compose/`, and CI fails when the
  two disagree. Two fields are not derived and survive a rewrite: `description`,
  and `owner: installer` on a variable the consumer must supply even though the
  compose has a default for it - "has a fallback" and "nobody needs to set it"
  are different claims, and only the second is safe to skip.
- **Secrets never get committed.** `compose/.env-example` documents the shape
  of the required `.env` (`VOICE_SAT_KEY`, `VOICE_SAT_PASSWORD`,
  `VOICE_SAT_HOST`, `VOICE_SAT_PORT`, `OVOS_CONFIG_FOLDER`, `OVOS_USER`, `TZ`,
  `XDG_RUNTIME_DIR`) with placeholder values — never fill it with a real key
  or password and never commit an actual `.env`. `compose/docker-compose.yml`
  itself only ever references `${VAR}` interpolations, never literal
  credentials — if a change needs a concrete value for local testing, put it
  in a local `.env` (untracked) and add the variable to `.env-example` with a
  placeholder, never a real one. `.gitignore` excludes `.env`;
  still, never commit a real `.env` file.
- **First-run credential bootstrap is the hub's job, not this repo's.** The
  satellite container only consumes an already-issued `VOICE_SAT_KEY` /
  `VOICE_SAT_PASSWORD` pair via environment variables passed at container
  start (see `satellite/files/entrypoint.sh`); it does not generate or store
  credentials itself. Do not add credential-generation logic here — that
  belongs in `HiveMind-core`.
- **Pin base images by floor, not by tracking `latest`.** Every
  non-base Dockerfile takes `ARG TAG=alpha` to select which `hivemind-base` /
  `hivemind-sound-base` tag to build from — when changing this, pin to a
  specific released tag rather than leaving an implicit `latest`, and say
  which tag and why in the PR.
- **Bad credentials must fail fast, not spin.** `hivemind-voice-sat` is
  started directly as the container's foreground process
  (`satellite/files/entrypoint.sh`); if a satellite image or compose change
  makes it retry a rejected key/password indefinitely instead of exiting, that
  is a regression — the container should exit non-zero so an orchestrator
  (compose, systemd, k8s) surfaces the failure instead of masking it as a
  silently-looping container.
- **Audio device/socket mounts are homelab-only by design.** The compose
  service bind-mounts `/dev/snd`, the host PulseAudio/PipeWire runtime
  sockets, and the pulse cookie — this only works on a machine with real
  audio hardware and a running user session; do not try to make this portable
  to a headless CI runner.
