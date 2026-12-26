# Compaction Tuning & Log Feedback Loop

Configure compaction using **percentages** whenever the harness supports them, then watch real session logs and adjust
from measured token data instead of guessing.

## 1. How different harnesses trigger compaction

| Harness     | Config keys                                         | Supports `%`? | Trigger behavior                                                                     |
| ----------- | --------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------ |
| OpenCode v2 | `compaction.{auto, background, buffer, keep.tokens}` | Yes (`buffer`) | Subtracts `output` first, then `buffer` (default: `max(15%, 16000)`!).               |
| Pi          | `compaction.{enabled, reserveTokens, keepRecentTokens}` | No (integers) | Triggers when `contextTokens > contextWindow - reserveTokens`.                       |
| Hermes      | `compression.{enabled, threshold, target_ratio}`    | Yes (`0.0–1.0`) | Triggers when usage reaches `threshold * context_length` (e.g. `0.7`).               |

### Two subtle traps to avoid

1. **Double reservation on 64k models (OpenCode v2 default):** with `context: 65536` and `output: 16384`, OpenCode
   computes `inputWindow = 49152`. With `buffer` unset, its default keeps `max(15%, 16000) = 16000` free *on top of*
   `output`, triggering compaction at **`33,152` tokens (~50% of 64k)**. Setting explicit `"buffer": "15%"` gives
   `49152 * 0.15 = 7373` free → trigger **`41,779` tokens** (reclaiming ~8.6k usable context without removing reply
   headroom).
2. **Rolling-summary snowball (Pi / iterative summarizers):** if each compaction merges into the previous summary
   without capping size, `summaryChars` can climb steadily (e.g. 8k → 26k → 45k chars = ~11k tokens just for the
   summary). Combined with a large `keepRecentTokens` (e.g. `20000`), almost the entire window is pinned and compaction
   fires every few turns.

## 2. Recommended starting config

- **OpenCode v2:**

  ```jsonc
  "compaction": {
    "auto": true,
    "background": true,
    "buffer": "15%",
    "keep": { "tokens": 15000 }
  }
  ```

- **Hermes:** `threshold: 0.7`, `target_ratio: 0.2`, `protect_last_n: 20`, `abort_on_summary_failure: true`.

- **Pi (integer-only):** watch session logs first; on 64k–128k windows, lowering `keepRecentTokens` from `20000` to
  `10000–12000` delays thrashing while keeping recent tool exchanges intact. On 64k models, `reserveTokens: 12288`
  avoids reserving more room than the model needs for a single reply.

## 3. What to watch in session logs

Collect and parse these five signals periodically (daily or after any mode/model change):

1. **Turn-1 input tokens** (system prompt + tools + skill descriptions).
   - Healthy for a narrow/lightweight mode on 64k: `< 16k` tokens.
   - Warning for any 64k mode: `> 28k` tokens (leaves too little room before compaction).
2. **Peak input tokens vs. declared trigger.**
   - If sessions repeatedly stop or error near trigger, lower `buffer`/`reserveTokens` only after confirming turn-1
     bloat is fixed.
3. **Compactions per session** (or per 100 messages).
   - Healthy: `0–2` in a typical session.
   - Thrashing: `≥ 4` compactions close together at nearly identical `tokensBefore` values.
4. **Summary size trend across compactions** (`len(summary)` from compaction #1 → #N).
   - Growing monotonically (`> 2x` from #1 to #5, or `> 25k` chars) signals summary snowball — start a fresh session or
     tighten summarization instructions/ratio.
5. **Template / API errors** (`cannot be reduced further`, `context size has been exceeded`, `reasoning_effort ... is
   not supported`).

## 4. Tuning loop

| Symptom in parsed logs                                 | Likely cause                                    | Fix                                                               |
| ------------------------------------------------------ | ----------------------------------------------- | ----------------------------------------------------------------- |
| Turn-1 input > 50% of trigger                          | Too many active skills / MCPs / verbose prompt  | Narrow skill profile & deny unused MCPs in that agent mode        |
| OpenCode compacts at ~50% of a 64k model               | Default `RESERVE_MIN = 16000` double-reserves   | Set explicit `"buffer": "15%"` in `compaction` config             |
| Back-to-back compactions at same `tokensBefore`        | `keep` + rolling summary ≈ trigger              | Lower `keep.tokens` / `keepRecentTokens`; start fresh if snowballed |
| Tool-call JSON cut off mid-argument                    | `max_out` too small (e.g. `8192`) for thinking  | Raise `max_out` to `16384` (and `ctx` accordingly)                |
| Compaction request itself times out                    | Engine prefill too slow at full `ctx`           | Lower `ctx`, enable flash attention / KV quant, or trim prompt    |
