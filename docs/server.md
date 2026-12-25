# hivemind-core

<!-- agent-hint
covers: the compose file for hivemind-core, client management, mounted files, the OVOS messagebus, listener.list
source: compose/docker-compose.yml, listener/Dockerfile, listener/files/entrypoint.sh, cli/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, satellite.md
-->

`compose/docker-compose.yml` runs hivemind-core and an admin container.
Use this page to start the server and to manage its clients.

## Start

Do the steps of the [README quickstart](../README.md#quickstart), or run:

```bash
docker compose --env-file compose/.env -f compose/docker-compose.yml up -d
```

| Container | Image | What it does |
| :--- | :--- | :--- |
| `hivemind_listener` | `smartgic/hivemind-listener` | runs `hivemind-core listen` |
| `hivemind_cli` | `smartgic/hivemind-cli` | waits for your `docker exec` commands |

Both containers use the host network, so the compose file maps no port.
On the first start hivemind-core writes `server.json` with its default values.
With the listener image, these values enable WebSocket on port 5678 and HTTP on port 5679, on all addresses.

To bind both transports to one address, run this command and restart the server:

```bash
docker exec -it hivemind_cli hivemind-core set-bind-host 127.0.0.1
docker restart hivemind_listener
```

## Connect OpenVoiceOS

The default agent of hivemind-core is the OVOS plugin.
It connects to the OVOS messagebus at `127.0.0.1:8181`.
The compose file starts no messagebus.
Run OpenVoiceOS on the same host, or set `host` and `port` in the `hivemind-ovos-agent-plugin` block of `server.json`.
hivemind-core starts without the messagebus, but it cannot answer an utterance until it connects.

The beta manual describes [OpenVoiceOS in containers](https://openvoiceos.github.io/beta-technical-manual/docker-deployment/).

## Manage clients

Run `hivemind-core` in the admin container.
It reads and writes the same files as the server.

```bash
docker exec -it hivemind_cli hivemind-core add-client --name kitchen \
    --allow ovos.utterance.handle --allow recognizer_loop:utterance
docker exec -it hivemind_cli hivemind-core list-clients
docker exec -it hivemind_cli hivemind-core allow-msg recognizer_loop:utterance 1
docker exec -it hivemind_cli hivemind-core delete-client 1
```

`1` is a node ID that `list-clients` prints.
Without `--allow`, a client starts with an empty list of allowed message types.
The server then denies each message from that client.
The output of `add-client` and `list-clients` holds passwords, so do not share it.

## Files

| Host folder | Folder in both containers | Content |
| :--- | :--- | :--- |
| `HIVEMIND_CONFIG_FOLDER` | `/home/hivemind/.config/hivemind-core` | `server.json` |
| `HIVEMIND_CONFIG_FOLDER` | `/home/hivemind/.config/hivemind` | the identity files |
| `HIVEMIND_SHARE_FOLDER` | `/home/hivemind/.local/share/hivemind-core` | the client database |
| `HIVEMIND_SHARE_FOLDER` | `/home/hivemind/.local/share/hivemind` | certificates |

Keep both folders when you recreate the containers.
Without them you lose the paired clients.

The containers run as user ID 1000 and group ID 1000.
Make the host folders before the first start, and make them writable for that user.
With Podman and a host user ID other than 1000, plain `userns_mode: keep-id` does not give that access.
Change it to `userns_mode: "keep-id:uid=1000,gid=1000"` in the compose file.

After you edit `server.json`, run `docker restart hivemind_listener`.

## Extra plugins

The listener image holds the packages of [`listener/files/requirements.txt`](../listener/files/requirements.txt).
`hivemind-audio-binary-protocol` is one of them.
The default `server.json` enables no binary protocol.

To install more packages at start, write them in `listener.list` in `HIVEMIND_CONFIG_FOLDER`.
The file has the format of a pip requirements file.
The container stops if the install fails.

The container runs pip only when `listener.list` differs from a saved copy.
The saved copy is in the `hivemind_local_state` volume, and the packages are in the container.
A recreated container therefore has the saved copy but not the packages.
After you recreate the container, delete the saved copy and restart:

```bash
docker exec hivemind_listener rm /home/hivemind/.local/state/hivemind/listener.state
docker restart hivemind_listener
```

---
[Home](index.md) · [Next →](satellite.md)
