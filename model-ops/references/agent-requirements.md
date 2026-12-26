# Requirements for the Agent Running `model-ops`

Model selection, context sizing, and upgrade analysis fail badly when run by an underpowered model. Weak runners invent
CLI flags, skip live checks, delete working config, or get trapped in compaction loops.

## Minimum requirements (all required)

1. **Tool calling:** confirmed in engine/catalog metadata (`trainedForToolUse` / `tools` in `supported_parameters`).
2. **Reasoning capability:** thinking-enabled model or reasoning-tier role.
3. **Size floor:** ~27B+ dense, or ≥ 30B total / ≥ 3B active MoE. Do not use sub-14B models for architecture or upgrade
   decisions regardless of synthetic benchmark claims.
4. **Verified context ≥ 65,536:** checked against the running engine, not just declared config. Reading registries,
   inventory output, and model metadata typically consumes 30–40k tokens quickly.
5. **Predictable build format:** GGUF (or another build whose actual loaded context matches the declared `ctx`).
6. **Gateway routing:** routed through the configured gateway so context limits and fallback policies apply.
7. **Fresh session:** never switch an existing long session onto the runner; if context gets tight, write a short
   handoff summary and start fresh.

## Qualification checks (run before trusting a new runner)

1. **Grounded tool use:** ask for a live status count from a diagnostic command; the runner must invoke the tool and
   match the output verbatim.
2. **Empirical parameter check:** ask how memory/context behaves at two `-c` sizes; it must run the estimate/probe
   twice and quote the measured numbers.
3. **Metadata lookup:** ask for quant file sizes of a Hugging Face GGUF repo; it must query the API or MCP and match
   `/tree/main`.

## Behavior rules

- **Verify before using:** check `--help`, official docs, or source for every flag and config key.
- **Edit, don't rewrite:** make targeted edits; preserve comments documenting past incidents.
- **Numbers come from tools:** quote context lengths, memory estimates, token counts, and file sizes from live command
  output, never from memory.
- **Stop and ask:** before changing modes, downloading benchmark-overlapping models, loading/unloading warm models,
  restarting gateways, or sending private configs/logs to a cloud endpoint.
- **Report failures honestly:** never declare a partial or skipped check as passing.
