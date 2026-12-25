# Chatroom, webchat and Matrix bot

<!-- agent-hint
covers: the three client compose files, their variables, how to reach the chatroom and webchat pages
source: compose/docker-compose.chatroom.yml, compose/docker-compose.webchat.yml, compose/docker-compose.matrix-bot.yml, chatroom/files/entrypoint.sh, matrix-bot/files/entrypoint.sh, webchat/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: server.md, configuration.md
-->

Three compose files run clients of hivemind-core.
Each of them needs a client on the server with `recognizer_loop:utterance` [allowed](server.md#manage-clients).

## Chatroom

The chatroom is a web page for text chat, on port 8985 in the container.
Set `SAT_KEY`, `SAT_PASSWORD`, `SAT_HOST` and `SAT_PORT` in `compose/.env`.

The compose file publishes no port.
To open the page on the Docker host, write this file as `compose/chatroom-ports.yml`:

```yaml
services:
  hivemind_chatroom:
    ports:
      - "127.0.0.1:8985:8985"
```

```bash
docker compose --env-file compose/.env -f compose/docker-compose.chatroom.yml \
    -f compose/chatroom-ports.yml up -d
```

Open `http://localhost:8985`.

## Webchat

The webchat container serves a page on port 9090.
Your browser then connects to hivemind-core itself.
You type the server address, port, access key and password in the page.

`hivemind-webchat` 1.0.0a1 and later listen only on `127.0.0.1` when `WEBCHAT_HOST` is not set.
Inside a container, the published port then reaches nothing.
Write this file as `compose/webchat-host.yml`:

```yaml
services:
  hivemind_webchat:
    environment:
      WEBCHAT_HOST: 0.0.0.0
```

```bash
docker compose --env-file compose/.env -f compose/docker-compose.webchat.yml \
    -f compose/webchat-host.yml up -d
```

The compose file publishes port 9090 on the host.
Open `http://localhost:9090`.
The [webchat deployment page](https://github.com/JarbasHiveMind/HiveMind-webchat/blob/dev/docs/deployment.md) covers access from other computers.

## Matrix bot

The Matrix bot connects one Matrix room to hivemind-core.
Set these variables in `compose/.env`:

- `VOICE_SAT_KEY`, `VOICE_SAT_PASSWORD`, `VOICE_SAT_HOST` and `VOICE_SAT_PORT`: the HiveMind client.
- `MATRIX_HOST`, `MATRIX_TOKEN`, `MATRIX_ROOM` and `MATRIX_BOT_NAME`: the Matrix account and room.

```bash
docker compose --env-file compose/.env -f compose/docker-compose.matrix-bot.yml up -d
```

The bot answers a message that contains its name.
At each start the entrypoint writes the shared identity from the `VOICE_SAT_*` values.

---
[← Prev](satellite.md) · [Home](index.md) · [Next →](configuration.md)
