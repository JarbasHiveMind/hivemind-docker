# HiveMind Docker documentation

<!-- agent-hint
covers: reading order of the pages and the parts of a HiveMind container mesh
source: compose/, docker-bake.hcl, selfhost/docker-compose.yml
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

Run hivemind-core, its satellites and its clients in containers.
The [README](../README.md) gives the install steps and the quickstart.

```mermaid
flowchart LR
    S[hivemind_satellite] --> L[hivemind_listener]
    C[hivemind_chatroom] --> L
    M[hivemind_matrix_bot] --> L
    B[browser with the webchat page] --> L
    L --> O[OVOS messagebus on the same host]
    A[hivemind_cli] -. same folders .- L
```

| Page | What you get there |
| :--- | :--- |
| [hivemind-core](server.md) | Start the server, add clients, find its files |
| [Voice satellite](satellite.md) | Give a satellite its identity and audio devices |
| [Chatroom, webchat and Matrix bot](bridges.md) | Start the client containers and reach their pages |
| [Compose variables](configuration.md) | Look up each variable |
| [Self-host stack](selfhost.md) | Build one stack with OVOS and chat bridges |
| [Images and tags](images.md) | Choose an image tag and verify a signature |
| [Build the images](build.md) | Build the images from source |
