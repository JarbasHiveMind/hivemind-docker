# Compose variables

<!-- agent-hint
covers: each variable that the compose files read, the files that read it and its default
source: compose/, contract.yml
generated: no
verify: python3 docs/check_examples.py
see: server.md, satellite.md, bridges.md
-->

The files in `compose/` read these variables.
Start from `compose/.env-example`, and pass your copy with `--env-file`.
"none" means that the compose file gives no default.

| Variable | Files | Default | Effect |
| :--- | :--- | :--- | :--- |
| `VERSION` | server, satellite, chatroom, webchat, matrix-bot | none | [image tag](images.md#tags) |
| `TZ` | server, satellite, chatroom, webchat, matrix-bot | none | time zone of the containers |
| `HIVEMIND_USER` | server, satellite | none | user name in the image paths; the images use `hivemind` |
| `HIVEMIND_CONFIG_FOLDER` | server, satellite | none | host folder for `server.json` and identity files |
| `HIVEMIND_SHARE_FOLDER` | server, satellite | none | host folder for the client database |
| `OVOS_CONFIG_FOLDER` | satellite | none | host folder with `mycroft.conf` |
| `XDG_RUNTIME_DIR` | satellite | none | runtime folder with the sound sockets |
| `VOICE_SAT_KEY` | satellite, matrix-bot | none | access key of the client |
| `VOICE_SAT_PASSWORD` | satellite, matrix-bot | none | password of the client |
| `VOICE_SAT_HOST` | satellite, matrix-bot | none | server address, for example `ws://192.168.1.10` |
| `VOICE_SAT_PORT` | satellite, matrix-bot | none | server port |
| `HIVEMIND_SITEID` | satellite | `default` | site ID of the satellite |
| `SAT_KEY` | chatroom | none | access key of the client |
| `SAT_PASSWORD` | chatroom | none | password of the client |
| `SAT_HOST` | chatroom | none | server address |
| `SAT_PORT` | chatroom | none | server port |
| `MATRIX_BOT_NAME` | matrix-bot | none | name that the bot answers to |
| `MATRIX_HOST` | matrix-bot | none | Matrix homeserver URL |
| `MATRIX_ROOM` | matrix-bot | none | Matrix room |
| `MATRIX_TOKEN` | matrix-bot | none | access token of the Matrix bot account |
| `STANDARD_MEMORY_LIMIT` | server, satellite, chatroom, webchat, matrix-bot | `1G` | memory limit of `hivemind_listener` and `hivemind_satellite` |
| `LIGHT_MEMORY_LIMIT` | server, satellite, chatroom, webchat, matrix-bot | `512M` | memory limit of the other containers |

"server" is `compose/docker-compose.yml`.
Each other name is the part after `docker-compose.` in the file name.

The names of the compose files, containers, variables and images are a public interface.
[`contract.yml`](../contract.yml) declares them, and [CI checks it](build.md#contract-check).

---
[← Prev](bridges.md) · [Home](index.md) · [Next →](selfhost.md)
