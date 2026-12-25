# HiveMind Docker

<!-- agent-hint
covers: what the repository builds, how to start hivemind-core with Docker Compose, links to all pages
source: compose/docker-compose.yml, compose/.env-example, docker-bake.hcl, base/Dockerfile
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This repository builds container images for a [HiveMind](https://github.com/JarbasHiveMind) mesh and holds the Docker Compose files that run them.
It covers hivemind-core, a voice satellite, a chatroom, a webchat page and a Matrix bot.

The CI publishes the images, for example `smartgic/hivemind-listener`, to `docker.io/smartgic` and to `ghcr.io/jarbashivemind/hivemind-docker`.
[Images and tags](docs/images.md) lists them.

## Install

You need Git, Docker and Docker Compose.
Clone the repository and copy the variable template:

```bash
git clone https://github.com/JarbasHiveMind/hivemind-docker.git
cd hivemind-docker
cp compose/.env-example compose/.env
```

Edit `compose/.env`.
Keep `VERSION=alpha`.
These pages describe the hivemind-core prereleases, because the `add-client --allow` command exists only in them.

## Quickstart

hivemind-core sends each utterance to an OpenVoiceOS messagebus at `127.0.0.1:8181`.
The compose file does not start OpenVoiceOS, so run it on the same host.

1. Make the two folders from `compose/.env`. The containers run as user ID 1000, which must be able to write in them.

   ```bash
   mkdir -p ~/hivemind/config ~/hivemind/share
   ```

2. Start hivemind-core and the admin container:

   ```bash
   docker compose --env-file compose/.env -f compose/docker-compose.yml up -d
   ```

3. Add a client for your first device:

   ```bash
   docker exec -it hivemind_cli hivemind-core add-client --name kitchen \
       --allow ovos.utterance.handle --allow recognizer_loop:utterance
   ```

The command prints a node ID, an access key and a password.
Give the access key and the password to the device.
The password is a secret.
A client with no allowed message type cannot send any message.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [hivemind-core](docs/server.md) | Clients, files, the OVOS messagebus and extra plugins |
| [Voice satellite](docs/satellite.md) | Audio, identity and plugins of the satellite container |
| [Chatroom, webchat and Matrix bot](docs/bridges.md) | The three client containers |
| [Compose variables](docs/configuration.md) | Each variable that the compose files read |
| [Self-host stack](docs/selfhost.md) | hivemind-core, OVOS and chat bridges built from `selfhost/` |
| [Images and tags](docs/images.md) | What each image runs, the channels, signatures and CI publishing |
| [Build the images](docs/build.md) | Buildx Bake, `scripts/bake.sh` and the contract check |
| [HiveMind manual: Docker deployment](https://jarbashivemind.github.io/HiveMind-community-docs/server/docker/) | Docker deployment of hivemind-core in the community docs |

## Related projects

- [HiveMind-core](https://github.com/JarbasHiveMind/HiveMind-core): the server that the listener image runs.
- [HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat): the voice satellite.
- [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer): runs the compose files of this repository.
- [ovos-docker](https://github.com/OpenVoiceOS/ovos-docker): OpenVoiceOS container images, and the CI workflow that builds these images.

## License

Apache License 2.0. See [LICENSE](LICENSE).
