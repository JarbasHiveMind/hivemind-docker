# AGENTS.md

`hivemind-docker` holds the Dockerfiles, Docker Compose files and build scripts of the HiveMind container images.
It holds no application code: each image installs packages from PyPI.

## Map

| Path | Content |
| :--- | :--- |
| `base/`, `sound-base/` | base images; `sound-base` adds the audio tools |
| `listener/`, `cli/` | hivemind-core server and admin images |
| `satellite/` | `hivemind-voice-sat` image and its entrypoint |
| `chatroom/`, `webchat/`, `matrix-bot/` | client images |
| `compose/` | one compose file for each deployment, and `.env-example` |
| `contract.yml` | the public interface of `compose/`, which ovos-installer uses |
| `docker-bake.hcl`, `scripts/bake.sh` | build of the images |
| `selfhost/` | a separate stack with OVOS and chat bridges, not built by CI |
| `scripts/` | tests, the contract check and the CI helpers |
| `docs/` | user documentation; start at `docs/index.md` |

## Test and check

`.github/workflows/pull-request.yml` runs these commands on each pull request to `dev`.
It installs PyYAML first.

```bash
python3 scripts/contract.py
python3 scripts/test_contract.py
python3 scripts/test_satellite_entrypoint.py
python3 scripts/test_hub_init.py
```

The same workflow builds the affected images without a push.
A build does not prove that a container works, so run the image that you change.
After a change in the documentation or in the files that it describes, run `python3 docs/check_examples.py`.

## Rules that a test or a workflow enforces

- `contract.yml` must match `compose/`. Run `python3 scripts/contract.py --write` after a change there.
  It keeps the `owner` and `description` fields.
- The satellite entrypoint selects the identity as `hivemind-voice-sat` does (`scripts/test_satellite_entrypoint.py`).
- The satellite entrypoint stops with an error when it has no credentials (same test).
- The chatroom and Matrix entrypoints pass `--shared` when `hivemind-client` has that option (same test).
- Each `ARG UV_PRERELEASE` default must be a value that uv accepts (same test).
- The self-host setup grants both utterance types and never `configuration.patch` (`scripts/test_hub_init.py`).
- The CI smoke test (`scripts/ci/smoke.sh`) runs `pip check` and imports the HiveMind serialization module.

## Other rules

- A consumer depends on compose file names, container names, variables and image names. Do not rename them.
- Versions come from `constraints-<channel>.txt` of ovos-releases. Keep no lockfile.
- Keep the `bitstring<5` cap until each channel uses a `hivemind-bus-client` that works with bitstring 5.
- Never commit a `.env` file or a real credential.
- Open a draft pull request into `dev`. Never push to `dev` or `master`.
- Never merge or change a release pull request.
- Use conventional commits, with `feat:` only for a change that a user can see.
- An agent starts each pull request, issue and comment with an AI disclosure that names the model.
- The license is Apache 2.0. Do not add a GPL or AGPL dependency.
- When the layout, commands or behaviour change, update this file and `docs/` in the same pull request.
