# Build the images

<!-- agent-hint
covers: scripts/bake.sh flags, build variables, bake groups and the contract check
source: scripts/bake.sh, docker-bake.hcl, scripts/contract.py, .github/workflows/pull-request.yml
generated: no
verify: python3 docs/check_examples.py
see: images.md
-->

Build the images with Docker Buildx Bake, through `scripts/bake.sh` or `docker buildx bake`.
A child image takes its base image from the same Bake run, so build with Bake.

`scripts/bake.sh` pushes to the registry by default.
For a local build, give both `--load` and `--no-push`:

```bash
./scripts/bake.sh -T listener --load --no-push
```

`--load` builds for `linux/amd64` only.

## Flags

| Flag | Effect |
| :--- | :--- |
| `-r`, `--registry` | registry of the image names |
| `-t`, `--tag` | image tag |
| `--latest-tag` | second tag, used when the tag is `stable` |
| `-v`, `--version` | version label |
| `-c`, `--channel` | constraints channel |
| `--ovos-releases-ref` | Git ref of ovos-releases |
| `--cache-to` | export the build cache, `min` or `max` |
| `-p`, `--platforms` | platforms, separated by commas |
| `-T`, `--targets` | Bake targets or groups |
| `--no-cache-from` | do not read the registry cache |
| `--no-push` | do not push |
| `--load` | load the images into the local Docker |
| `--ensure-binfmt` | install the emulation for other architectures |
| `--no-binfmt` | do not install the emulation |
| `--builder` | Buildx builder name |
| `-h`, `--help` | print the help |

The groups are these:

| Group | Targets |
| :--- | :--- |
| `default` | `stack`, `services` |
| `stack` | `base`, `sound-base`, `listener` |
| `services` | `listener`, `cli`, `chatroom`, `webchat`, `matrix-bot`, `satellite` |

The help text also names `skills` and `guis`, which this repository does not define.

## Variables

Set a variable in the environment, or use its flag when one exists.
`scripts/bake.sh` exports its values, so they replace the defaults of `docker-bake.hcl`.

| Variable | `scripts/bake.sh` | `docker-bake.hcl` |
| :--- | :--- | :--- |
| `REGISTRY` | `docker.io/smartgic` | `docker.io/smartgic` |
| `TAG` | `alpha` | `alpha` |
| `LATEST_TAG` | `latest` | `latest` |
| `VERSION` | the value of `TAG` | `alpha` |
| `CHANNEL` | `alpha` | `alpha` |
| `UV_PRERELEASE` | `allow` | `allow` |
| `OVOS_RELEASES_REF` | `main` | `main` |
| `CACHE_REPO` | `ghcr.io/openvoiceos/ovos-docker-cache` | `ghcr.io/jarbashivemind/hivemind-docker-cache` |
| `CACHE_TO` | empty | empty |
| `MIRROR_REGISTRY` | empty | empty |
| `PLATFORMS` | `linux/amd64,linux/arm64` | not a variable |
| `TARGETS` | `default` | not a variable |
| `PUSH` | `true` | not a variable |
| `LOAD` | `false` | not a variable |
| `CACHE_FROM` | `true` | not a variable |
| `ENSURE_BINFMT` | `auto` | not a variable |
| `BUILDER` | `ovos-bake` | not a variable |

To read the build cache of this repository, set `CACHE_REPO` to the `docker-bake.hcl` value.

For the testing and stable channels, CI sets `UV_PRERELEASE=if-necessary-or-explicit`.
Set the same value for a local build of these channels.
To see the resolved configuration, run `docker buildx bake --print services`.

## Contract check

ovos-installer runs the compose files of this repository.
[`contract.yml`](../contract.yml) declares what it can rely on.
CI fails when this file and `compose/` differ.
After a change in `compose/`, rewrite the file, then check it:

```bash
python3 scripts/contract.py --write
python3 scripts/contract.py
```

The script needs PyYAML.

---
[← Prev](images.md) · [Home](index.md)
