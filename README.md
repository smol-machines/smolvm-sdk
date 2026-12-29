# smolvm SDKs

**Starting a new project? Use [smol](https://github.com/smol-machines/smol), the maintained SDK.** It runs microVM
sandboxes locally without a server, or on smol cloud:

```bash
npm install smolmachines   # Node:   import { Machine } from 'smolmachines'
pip install smolmachines   # Python: from smol import Machine
```

Its [README](https://github.com/smol-machines/smol#install) has the quick starts and the Go and Rust SDKs.

## Clients in this repository

These are the earlier HTTP clients for a running smolvm server. The Node and Python ones are not published
to a registry, so install them from a checkout. The `smolvm` package on PyPI is not ours, and the one on npm is an
empty placeholder.

| Client | Use it from |
|--------|-------------|
| [smolvm-node](./smolvm-node/) | a checkout: `npm install /path/to/smolvm-sdk/smolvm-node` |
| [smolvm-python](./smolvm-python/) | a checkout: `pip install -e /path/to/smolvm-sdk/smolvm-python` |
| [smolvm-go](./smolvm-go/) | its Go module path, see its [README](./smolvm-go/README.md#installation) |

## Features

All SDKs provide:

- **Sandbox Management** - Create, start, stop, delete sandboxes
- **Command Execution** - Run commands directly in the microVM
- **Container Support** - Run OCI containers (Docker images) inside sandboxes
- **Volume Mounts** - Mount host directories into sandboxes
- **Resource Control** - Configure CPU and memory limits
- **Streaming Logs** - Stream stdout/stderr from sandboxes
- **Language Presets** - Quick helpers for Python, Node.js, etc.

## Requirements

- smolvm server running (default: `http://127.0.0.1:8080`)
- macOS with Apple Silicon, or Linux with KVM support

## API Consistency

All SDKs follow the same API patterns:

| Operation | Node.js | Python |
|-----------|---------|--------|
| Create sandbox | `Sandbox.create(config)` | `await Sandbox.create(config)` |
| Execute command | `sandbox.exec(cmd)` | `await sandbox.exec(cmd)` |
| Run in container | `sandbox.run(image, cmd)` | `await sandbox.run(image, cmd)` |
| Quick execution | `quickExec(cmd)` | `await quick_exec(cmd)` |
| Context manager | `using sandbox = ...` | `async with Sandbox(...) as sandbox:` |

## Regenerating the model layer

Each SDK re-exports an OpenAPI-generated model layer purely for
compatibility validation — the hand-written types are the source of truth, and
the SDKs run fine without the generated code (its absence is tolerated at
import). The generated code is `.gitignore`d (`smolvm-python/smolvm/generated`,
`smolvm-node/src/generated`); regenerate it from the spec with:

```bash
./scripts/generate-sdks.sh
```

It reads `openapi.json` at the repo root and emits both the Python
(dataclasses, via `datamodel-code-generator`) and Node (typescript-fetch, via
`openapi-generator-cli`) models. Each language is skipped with a warning if its
toolchain is absent:

```bash
pip install "datamodel-code-generator>=0.25"   # Python
(cd smolvm-node && npm install)                # Node (openapi-generator-cli needs Java)
```

When the server API changes, refresh the spec first (it is the single source of
truth for both SDKs), then regenerate:

```bash
curl -s http://127.0.0.1:8080/api-docs/openapi.json > openapi.json
./scripts/generate-sdks.sh
```

## Contributing

See the main [smolvm repository](https://github.com/smol-machines/smolvm) for contribution guidelines.

## License

MIT
