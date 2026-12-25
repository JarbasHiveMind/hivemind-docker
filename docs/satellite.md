# Voice satellite

<!-- agent-hint
covers: the satellite compose file, identity selection, audio devices, mycroft.conf, satellite.list
source: compose/docker-compose.satellite.yml, satellite/Dockerfile, satellite/files/entrypoint.sh, satellite/files/requirements.txt
generated: no
verify: python3 docs/check_examples.py
see: server.md, configuration.md
-->

`compose/docker-compose.satellite.yml` runs `hivemind-voice-sat` on a device with a microphone and a speaker.
The satellite runs the wake word, speech-to-text and text-to-speech plugins, and sends text to hivemind-core.

## Start

1. On the server, [add a client](server.md#manage-clients) and allow `ovos.utterance.handle` and `recognizer_loop:utterance`.
   With `ovos-dinkum-listener` `0.8.0a1` or later, the satellite sends the first type. Earlier releases send the second type.
2. On the satellite, set the `VOICE_SAT_*` values and the folders in `compose/.env`.
3. Make the folders, and make them writable for user ID 1000.
4. Start the two containers:

```bash
docker compose --env-file compose/.env -f compose/docker-compose.satellite.yml up -d
```

The file starts `hivemind_satellite` and `hivemind_cli`.
`hivemind_cli` mounts the same configuration folder, so you can write the satellite identity from it.

## Identity

The entrypoint selects the credentials in this order:

1. The identity of the application, `voice-sat/_identity.json` in `HIVEMIND_CONFIG_FOLDER`. Only a satellite release that names itself reads this file.
2. The shared identity, `_identity.json` in `HIVEMIND_CONFIG_FOLDER`.
3. `VOICE_SAT_KEY`, `VOICE_SAT_PASSWORD` and `VOICE_SAT_HOST` from the environment.

With an identity file, the entrypoint passes no argument to the satellite.
It then ignores the `VOICE_SAT_*` values and `HIVEMIND_SITEID`.

With no identity file and a missing value, the container stops with an error.
The log names the missing values and the command to use.

To store an identity, run this command and restart the satellite:

```bash
docker exec -it hivemind_cli hivemind-client --app voice-sat set-identity \
    --key <key> --password <password> --host ws://<server> --port 5678
docker restart hivemind_satellite
```

A `hivemind-voice-sat` release before `2.2.6a1` reads only the shared identity.
For such an image, use `--shared` in place of `--app voice-sat`.
If `hivemind-client --help` does not list `--shared`, use neither option.
When a credential is missing, the satellite log prints the command that your image needs.

## Audio

The container needs the audio of the host:

- the device `/dev/snd`
- the PulseAudio and PipeWire sockets in `XDG_RUNTIME_DIR`
- the file `~/.config/pulse/cookie` of the user who runs Compose

The entrypoint writes `~/.asoundrc` for the sound server that answers, PipeWire first.
To use your own file, put it in `OVOS_CONFIG_FOLDER` with the name `asoundrc`.

## Configuration and plugins

The container reads `mycroft.conf` from `OVOS_CONFIG_FOLDER`, which it mounts read-only.
The [HiveMind-voice-sat documentation](https://github.com/JarbasHiveMind/HiveMind-voice-sat/blob/dev/docs/configuration.md) describes the keys.
The file `mycroft.conf.example` at the repository root is not valid JSON, so do not copy it as it is.

The image holds the packages of [`satellite/files/requirements.txt`](../satellite/files/requirements.txt).
The build also adds `ovos-ww-plugin-precise-onnx` when the channel permits it.

To install more packages at start, write them in `satellite.list` in `OVOS_CONFIG_FOLDER`.
The file has the format of a pip requirements file.

---
[← Prev](server.md) · [Home](index.md) · [Next →](bridges.md)
