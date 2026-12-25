# Self-host stack

<!-- agent-hint
covers: the selfhost compose stack, its profiles, how each bridge gets credentials, its limits
source: selfhost/docker-compose.yml, selfhost/.env.example, selfhost/bootstrap/hub-init.sh, selfhost/bootstrap/wait-for-creds.sh, selfhost/hub/Dockerfile, selfhost/bridges/
generated: no
verify: python3 docs/check_examples.py
see: server.md
-->

`selfhost/docker-compose.yml` builds hivemind-core, OpenVoiceOS and chat bridges on one machine.
It builds the hivemind-core and bridge images locally and does not use the `smartgic` images.
No workflow builds or starts this stack.
`scripts/test_hub_init.py` tests only the client setup script, against a stub.

## Start

```bash
cd selfhost
cp .env.example .env
docker compose --profile hackchat up -d
```

The server service runs hivemind-core, the OVOS messagebus, `ovos-core` and `ovos-audio`, with the essential skills and the date and time skill.
The compose file names this service `hub`, and the commands on this page use that name.
Each profile in this table starts the server service and these services:

| Profile | Services beside the server |
| :--- | :--- |
| `matrix` | `matrix-conduit`, `matrix-bridge` |
| `mattermost` | `mattermost-db`, `mattermost`, `mattermost-bridge` |
| `deltachat` | `deltachat-bridge` |
| `hackchat` | `hackchat-bridge` |
| `twitch` | `twitch-bridge` |
| `telegram` | `telegram-bridge` |
| `baresip` | `asterisk`, `baresip-bridge` |

The `media-player` profile starts only the `media-player` service.

The `twitch`, `telegram` and `baresip` bridges build from the Git repository of each bridge.

| Service | Host address |
| :--- | :--- |
| `hub` | `127.0.0.1:5678` |
| `media-player` | `127.0.0.1:5680` |
| `matrix-conduit` | `127.0.0.1:6167` |
| `mattermost` | `127.0.0.1:8065` |

The `asterisk` and `baresip-bridge` services use the host network.
The Asterisk configuration is in `selfhost/infra/asterisk/`.

## Permission error at start

The server image does not create the folders that its volumes mount on, such as `/creds`.
Docker creates a missing mount point for root, but the server runs as user `hivemind`.
If the server service stops with a permission error, give the volumes to that user:

```bash
docker compose --profile hub run --rm --user root --entrypoint chown hub \
    -R hivemind:hivemind /creds /home/hivemind/.config /home/hivemind/.local/share
```

## Mattermost database

The `mattermost-db` service does not start, because PostgreSQL 18 images refuse a volume at `/var/lib/postgresql/data`.
Before you start the `mattermost` profile, write this file as `selfhost/docker-compose.override.yml`:

```yaml
services:
  mattermost-db:
    volumes: !override
      - mattermost-db-data:/var/lib/postgresql
```

Compose reads this file together with `docker-compose.yml`.

## Credentials of the bridges

At start, the server service creates one client for each bridge name, for all seven bridges.
It allows `ovos.utterance.handle` and `recognizer_loop:utterance` for each client.
It writes the access key and the password to `/creds/<bridge>.env` in a shared volume.
It keeps a file that exists.

| Bridge | How it gets the credentials |
| :--- | :--- |
| `mattermost`, `deltachat`, `hackchat` | reads its file from the shared volume |
| `telegram` | from `HIVEMIND_ACCESS_KEY` and `HIVEMIND_PASSWORD` in `.env` |
| `matrix` | from an identity that you store, see below |
| `twitch`, `baresip` | the stack passes none |

To read the Telegram credentials, run:

```bash
docker compose --profile telegram exec hub cat /creds/telegram.env
```

For Matrix, read `/creds/matrix.env` in the same way, then store the identity in the bridge volume:

```bash
docker compose --profile matrix run --rm --entrypoint hivemind-client matrix-bridge \
    --app matrix-bridge set-identity --key <key> --password <password> --host ws://hub --port 5678
```

For `twitch` and `baresip`, set `HIVEMIND_ACCESS_KEY` and `HIVEMIND_PASSWORD` on the service in your own override file.

## Settings

| Variable | Default | Effect |
| :--- | :--- | :--- |
| `TZ` | `UTC` | time zone of the server service |
| `MATRIX_HOMESERVER` | `http://matrix-conduit:6167` | Matrix homeserver |
| `MATRIX_TOKEN` | empty | access token of the Matrix bot account |
| `MATRIX_ROOM` | `#hivemind:localhost` | Matrix room |
| `MATTERMOST_URL` | `mattermost` | Mattermost server |
| `MATTERMOST_EMAIL` | empty | login of the Mattermost bot |
| `MATTERMOST_PASSWORD` | empty | password of the Mattermost bot |
| `MATTERMOST_TAG` | `@hivemind_bridge_bot` | tag that calls the bot |
| `DELTACHAT_EMAIL` | empty | e-mail account of the bot |
| `DELTACHAT_EMAIL_PASSWORD` | empty | password of that account |
| `HACKCHAT_CHANNEL` | `hivemind-selfhost` | hack.chat channel |
| `HACKCHAT_USERNAME` | `HiveMindBot` | name of the bot |
| `TWITCH_CHANNEL` | empty | Twitch channel, without `#` |
| `TWITCH_OAUTH` | empty | OAuth token of the Twitch bot |
| `TWITCH_NICKNAME` | `hivemind_bot` | name of the Twitch bot |
| `TELEGRAM_TOKEN` | empty | token from BotFather |
| `HIVEMIND_ACCESS_KEY` | empty | access key for `telegram-bridge` |
| `HIVEMIND_PASSWORD` | empty | password for `telegram-bridge` |
| `SIP_USER` | `assistant` | SIP user of the `baresip` bridge |
| `SIP_PASSWORD` | `assistantpass` | SIP password of the `baresip` bridge |

The values in `.env` replace these defaults.
For the Mattermost server of this stack, set `MATTERMOST_URL=http://mattermost:8065`.
The bridge reads a value with no scheme, such as `mattermost`, as an HTTPS server on port 443.
`.env.example` sets `MATTERMOST_URL=127.0.0.1`, which is the bridge container itself.
Create the bot account in Mattermost at `http://localhost:8065`.

The stack does not read `HIVEMIND_LANG` from `.env`.

## Media player

The `media-player` profile runs a second hivemind-core with the media player agent.
Its audio outputs discard the sound, so it tests the playback messages only.
It has no client at start.
Add one in its container, and allow the message types that your client sends:

```bash
docker compose --profile media-player exec media-player \
    hivemind-core add-client --name player --allow ovos.common_play.play
```

`selfhost/bootstrap/hub-init.sh` lists the playback types.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](images.md)
