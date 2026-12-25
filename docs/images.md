# Images and tags

<!-- agent-hint
covers: the images, their ports, the channel tags, signature check and the publishing workflows
source: docker-bake.hcl, */Dockerfile, .github/workflows/
generated: no
verify: python3 docs/check_examples.py
see: build.md
-->

The CI workflows publish each image to `docker.io/smartgic` and to `ghcr.io/jarbashivemind/hivemind-docker`.
Use this page to choose an image and a tag.

| Image | Bake target | Runs | Port |
| :--- | :--- | :--- | :--- |
| `hivemind-base` | `base` | base layer of the other images | none |
| `hivemind-sound-base` | `sound-base` | base layer with ALSA, PulseAudio and PipeWire tools | none |
| `hivemind-listener` | `listener` | `hivemind-core listen` | 5678 |
| `hivemind-cli` | `cli` | `hivemind-core` and `hivemind-cli` for `docker exec` | none |
| `hivemind-satellite` | `satellite` | `hivemind-voice-sat` | none |
| `hivemind-chatroom` | `chatroom` | `hivemind-flask-chatroom` | 8985 |
| `hivemind-webchat` | `webchat` | `hivemind-webchat` | 9090 |
| `hivemind-matrix-bot` | `matrix-bot` | `HiveMind-matrix` | none |

The Port column gives the port that the Dockerfile exposes.
The listener, chatroom and webchat images have a health check.
Each image is built for `linux/amd64` and `linux/arm64`.

## Tags

| Tag | Versions come from |
| :--- | :--- |
| `alpha` | `constraints-alpha.txt`, prereleases permitted |
| `testing` | `constraints-testing.txt`, stable version ranges |
| `stable` | `constraints-stable.txt`, stable version ranges |
| `latest` | the same image as `stable` |

The constraints files are in [ovos-releases](https://github.com/OpenVoiceOS/ovos-releases).
A constraints file does not list every package, and it sets no version for a package that it does not list.
`constraints-stable.txt` lists no HiveMind package.
The webchat and Matrix bot images hold a prerelease on every channel, because their requirements files name one as the lowest version.
The CI also adds a dated tag `<channel>-YYYYMMDD` at each publish.
To go back to an earlier image, set `VERSION` to a dated tag.

Use `alpha` for hivemind-core.
The stable releases of hivemind-core do not have `add-client --allow` or `set-bind-host`.

## Verify a signature

The CI signs each published image with cosign:

```bash
cosign verify \
  --certificate-identity-regexp 'github.com/(JarbasHiveMind/hivemind-docker|OpenVoiceOS/ovos-docker)' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  docker.io/smartgic/hivemind-listener:alpha
```

## Publishing

The workflows call `build-images.yml` of [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker).
An image gets its channel tag only after its checks pass on both platforms.

| Workflow | Runs | Builds |
| :--- | :--- | :--- |
| `PR build` | on a pull request to `dev` | the affected images, `alpha`, no publish |
| `Publish on push` | on a push to `dev` | the affected images, each channel |
| `Publish on constraints change` | on `40 * * * *` and on a request from ovos-releases | images with a changed package |
| `Weekly rebuild` | on `0 3 * * 2`, `0 5 * * 2` and `0 7 * * 2` (UTC) | all images of one channel |
| `Record build state` | after a publish workflow | writes the `build-state` branch |

---
[← Prev](selfhost.md) · [Home](index.md) · [Next →](build.md)
