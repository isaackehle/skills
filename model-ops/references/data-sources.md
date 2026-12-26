# Data Sources for `model-ops`

Read-only queries for checking model metadata, quant sizes, and cloud offerings before downloading or changing configs.

## Hugging Face Hub (no auth required)

```bash
# Search GGUF repos
curl -s 'https://huggingface.co/api/models?search=<name>&filter=gguf&sort=downloads&limit=10'

# Native context, architecture, chat template (check for tool-calling support)
curl -s 'https://huggingface.co/api/models/<owner>/<repo>?expand[]=gguf'

# Recursive file list and exact byte sizes (catches shards, mmproj, MTP, engram subfolders)
curl -s 'https://huggingface.co/api/models/<owner>/<repo>/tree/main?recursive=true'
```

What to inspect before downloading:

- Main shard count (`-00001-of-0000N.gguf`) and total bytes.
- Companion vision projector (`mmproj-*.gguf`) if the model is multimodal.
- Optional speculative/MTP draft heads or engram tables (`mtp-*.gguf`, `engram/*`).
- Model card runtime notes (avoid experimental packings unsupported by your engine build).
- Chat template `tools` / `reasoning_effort` handling.

Optional agent helpers:

- **Hugging Face MCP:** `https://huggingface.co/mcp` (search repos, inspect metadata and files from inside an agent).
- **Official CLI skill:** `hf` CLI (`huggingface/skills@hf-cli`).

## Local inference engines

- **`llama-swap` / `llama-server`:**
  - `curl -s http://127.0.0.1:<port>/v1/models` — listed model IDs.
  - `curl -s http://127.0.0.1:<port>/running` — currently loaded model, exact launch `cmd` (including `-c`,
    `--parallel`, `--mmproj`), and `ttl`.
- **LM Studio:**
  - `lms ls --json` — stored models, `format`, `maxContextLength`, `trainedForToolUse`, `vision`.
  - `lms ps` — currently loaded models, active context, parallel slots, TTL.
  - `lms load <key> -c <ctx> --estimate-only -y` — memory estimate for GGUF builds.
  - `curl -s http://127.0.0.1:1234/api/v0/models` — `loaded_context_length` and capabilities.

## Cloud model lists

```bash
curl -s https://openrouter.ai/api/v1/models   # id, context_length, supported_parameters, pricing
curl -s https://opencode.ai/zen/v1/models     # OpenCode Zen / Go offerings
```
