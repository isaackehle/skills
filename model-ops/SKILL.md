---
name: model-ops
description: "Generic local and cloud LLM lifecycle: choosing models, matching context windows across engine, gateway, and agent tools, tuning percentage-based compaction thresholds from real session logs, gating mode changes and benchmark-overlapping downloads, and running canary/snapshot/rollback upgrades. Use before changing a model, context window, or max_out; when an agent compacts in a loop, hits overflow errors, or forces frequent new sessions; when upgrading inference runtimes or gateways; or when running a model bake-off."
license: MIT
metadata:
  author: isaackehle
  version: "1.0.0"
  last_verified: "2026-12-26"
---

# Model Ops: Selection, Context Contract, Compaction & Upgrades

A portable procedure for selecting, serving, compacting, and upgrading LLM models across local inference engines
(llama.cpp / `llama-swap`, LM Studio, etc.), OpenAI-compatible gateways (e.g. LiteLLM), and agent harnesses (OpenCode,
Pi, Hermes, Kilo, and similar).

Keep environment-specific hosts, storage paths, version pins, and decision logs in a local overlay skill or repository
config (do not hardcode them in this public skill).

## 0. Who may run this skill

Model selection and runtime upgrades require multi-source comparison and tool verification. Before starting, satisfy
every requirement in [references/agent-requirements.md](references/agent-requirements.md):

- Reasoning model with verified tool calling, loaded at **≥ 65,536 context**.
- Reached through the configured gateway (not a raw engine provider list that omits context limits).
- Started in a **fresh session** (never switch a long session mid-flight; switching forces an expensive compaction on
  the incoming model).
- Ask the operator before sending configs, topology, or session logs to any cloud model.

## 1. Pre-flight decision gate (ask first)

Before **changing agent modes**, **swapping a default role**, or **downloading another model that shares the same
benchmark tier** as an already-installed model, stop and confirm:

1. **Role intent:** Is this replacing a standard role, adding a temporary test/uncensored/abliterated variant, or
   filling a distinct capability slot (e.g. vision, OCR, long-context, fast chat)?
2. **Benchmark overlap:** What does the candidate improve over what is already on disk (quant quality, KLD drift,
   tool-call reliability, native MTP/speculative decoding, vision `--mmproj`, context length, or refusal removal)?
3. **Storage & memory cost:** Total download size (including shards, `mmproj`, MTP/engram tables) plus estimated KV
   cache at the target context length vs. the host's RAM budget.
4. **Retention & exit plan:** Will the existing model stay as a standing option (for A/B comparison or fallback), and
   how will the operator switch *back* to standard roles after testing?
5. **Cloud fallback policy:** Local test, private, or abliterated/uncensored roles should normally disable cloud
   fallback so requests never silently route off-host.

## 2. Storage contract (single source of truth)

Keep every model weight file referenced by the engine under one documented directory root (for example
`<models_root>/<group>/`), grouped by purpose (`resident/`, `code/`, `vision/`, `ocr/`, `long/`, `bakeoff/`), with a
short manifest file listing repo, quant, size, and companion files (`mmproj`, MTP draft, engram table).

**Removal gatekeeping — never delete weights first:**

1. Remove or re-point the role in your registry/config **and** remove the engine entry in the same change.
2. Only then delete the file(s). Deleting a file while an engine entry still points to it causes runtime 500s
   ("upstream command exited prematurely") at request time rather than at config validation time.
3. Retain bake-off runners-up as standing options when comparisons are still open; remove them only as a recorded
   decision, not ad hoc cleanup.
4. Run a path-existence check in lint/health tooling so missing weights or companion `--mmproj` files fail before
   traffic hits them.

## 3. The context-window contract

Every serving role declares one `ctx` and one `max_out`. Every layer must agree:

| Layer                | What to check                                                       | Must be                                           |
| -------------------- | ------------------------------------------------------------------- | ------------------------------------------------- |
| Model native max     | GGUF metadata or model card (`context_length`)                      | ≥ `ctx`                                           |
| Engine launch config | `-c <ctx>` (llama-server / llama-swap) or per-model load default    | = `ctx` (or `ctx * parallel` for multi-slot pool) |
| Engine loaded state  | Running command line / `/v1/models` / `/api/v0/models`              | = `ctx`                                           |
| Gateway metadata     | `max_input_tokens` / `max_tokens`                                   | `ctx - max_out` / `max_out`                       |
| Tool / agent config  | Model `context` / `output` (or `contextWindow` / `maxTokens`)       | `ctx` / `max_out`                                 |
| Output budget        | Explicit `max_out`                                                  | Typically `ctx / 4` (≥ `16384` for thinking+tool) |

Key rules:

- **Thinking + tool calling needs `max_out ≥ 16384`:** smaller caps (e.g. `8192`) truncate reasoning traces mid-JSON.
- **Tool-facing roles need a 64k context floor (`65536`):** modern agent harnesses load substantial system prompts, tool
  schemas, and skill descriptions before turn 1.
- **Watch multi-slot KV division:** in `llama.cpp`, `-c 131072 --parallel 4` gives each slot ~32k, not 131k. Verify the
  effective per-slot budget against the role's declared `ctx`.
- **Prefer GGUF** where exact context enforcement and predictable memory estimates matter; some safetensors/MLX loaders
  ignore requested context limits or exclude KV cache from memory estimates.

## 4. Compaction tuning (percentages + log feedback loop)

Always prefer **percentage-based compaction buffers/thresholds** where a harness supports them so settings scale cleanly
across 32k, 64k, 128k, and 160k+ models instead of double-reserving fixed token amounts.

See [references/compaction-tuning.md](references/compaction-tuning.md) for:

- Trigger math across OpenCode v2 (`buffer: "15%"` vs. fixed `16000` minimum), Pi (`reserveTokens` / `keepRecentTokens`
  integers), and Hermes (`threshold: 0.7`, `target_ratio: 0.2`).
- Common failure modes (double reservation on 64k models, rolling-summary snowball, base-prompt bloat before turn 1).
- The log-watching and parsing workflow to measure real turn-1 tokens, peak context, compaction frequency, and summary
  growth before tuning.

## 5. Procedure: change or bake off a role's model

1. **Pre-flight gate (§1):** confirm role, overlap, fit, retention, and cloud-fallback isolation.
2. **Baseline & snapshot:** capture current health, inventory, loaded context, and back up configs/DBs before touching
   anything.
3. **Inspect Hub metadata first (no download yet):** see [references/data-sources.md](references/data-sources.md). Check
   exact file tree (`/tree/main?recursive=true`), shard layout, `gguf.context_length`, `gguf.chat_template` tool
   handling, required `mmproj` / MTP / engram files, and runtime compatibility.
4. **Check memory fit:** `quant size + companion files + KV cache` vs. host RAM minus OS overhead. Rough KV budget:
   ~1–2 GB per 32k for ~3B-active MoE; ~3–6 GB per 32k for dense 27–32B. Account for concurrently warm models.
5. **Qualify live in a fresh session:**
   - Verify the engine actually loaded at `-c <ctx>` (and `--mmproj` if vision).
   - Run a real tool-calling loop and confirm valid JSON arguments and grounded output.
   - If reasoning-enabled, confirm thinking terminates within `max_out`.
   - Measure **turn-1 prompt tokens** in the narrowest real agent mode and test one real compaction near the trigger.
   - Run a fill test (~75% of `ctx - max_out`) within the client timeout.
6. **Record & deploy:** update registry, engine config, and gateway/tool configs together; lint; deploy; smoke-test with
   cloud fallback off.
7. **Keep the old model warm/on disk** until the replacement completes at least one real working session.

## 6. Download & load traps

- **Split repos and draft files:** verify which file contains `token_embd` before downloading; draft/MTP files load as
  broken main models if selected by mistake.
- **Companion files:** multimodal GGUFs need their matching `--mmproj` file passed explicitly or image inputs fail.
- **Unsupported quantization packings:** check the model card's engine/runtime requirement before pulling experimental
  ternary/custom quants.
- **Stop strings & reasoning levels:** some models leak turn markers into tool calls without stop strings, or reject
  specific `reasoning_effort` values (`"medium"` rejected when template supports only `low|high|xhigh`).
- **Mid-session model switching:** never swap models inside a bloated session; start fresh with a short handoff note.

## 7. Upgrade & rollback procedure

Treat every runtime, gateway, CLI, or model change as a staged rollout:

1. **Pin & changelog:** record old version → new version, check breaking changes (DB migrations, schema renames, removed
   flags, UI wheel regressions).
2. **Snapshot:** configs, env files, lockfiles/receipts, DB dump (if stateful), and exact version manifest.
3. **Canary host first:** upgrade one host, verify requirements/health checks, run real requests (with fallback off),
   and watch one working session before rolling further.
4. **Roll host by host:** snapshot → check → upgrade → check → smoke-test.
5. **Rollback:** restore snapshot files + DB dump, reinstall pinned version with frozen dependency constraints, re-run
   health checks, and record the incident.

## 8. Hard rules

- Never trust a declared context you have not verified loaded on the running engine.
- Never use a CLI flag or config key you have not verified in `--help`, official docs, or source.
- Never download a duplicate model without checking existing storage first.
- Never delete a model file before removing its role and engine entry.
- Never let test, private, or abliterated/uncensored roles silently fall back to cloud endpoints.
- Always report partial runs or failures verbatim with the command output.
