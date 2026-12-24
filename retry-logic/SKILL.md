---
name: retry-logic
description: Bounded retry discipline — at most three attempts at a failing operation, each one different, then stop and surface the problem instead of looping. Use when a tool call, command, or fix fails repeatedly.
license: MIT
metadata:
  version: "2.0.0"
---

# Retry Logic

**Maximum three attempts at any failing operation. Then stop and ask.**

The failure this prevents is the unproductive loop: re-attempting the same
failing call with cosmetic variations, burning time and context while making no
progress. It is a real and expensive failure mode — one production system has
retired a model from service for exactly this behavior.

## The rule

1. **Attempt 1** — the obvious approach.
2. **Attempt 2** — only after reading the actual error. Must differ in
   *substance*, not wording. Re-running the same command hoping for a different
   result does not count as an attempt, it counts as a loop.
3. **Attempt 3** — a genuinely different strategy: a different tool, a different
   layer, a scripted approach instead of an interactive one.
4. **Stop.** Report what was tried, what each attempt returned, and what you
   believe is actually wrong. Ask for direction.

## What counts as a different attempt

Different: changing the anchor, changing the tool, checking an assumption you
had not verified, reading the file or the logs you had been inferring from.

Not different: the same call with reordered arguments, the same string with
different quoting, or the same request phrased more emphatically.

## Read the error before retrying

Most repeat failures are the same error twice because the first one was not
read. The error text usually names the problem. Quote it to yourself before
deciding on attempt two.

## Escalate early when the signal is clear

Some failures should not consume three attempts at all — stop after one:

- Permission or authentication denied — retrying will not grant access.
- A resource that does not exist — confirm the name before trying again.
- A rate limit or quota — retrying immediately makes it worse.
- An operation that is not idempotent and may have partly succeeded. Verify
  actual state before any retry, or a "failed" write becomes a duplicate.

## When you stop

Say plainly what is blocked and what you need. Do not present a partial result
as a success, and do not quietly drop the task. A clear stop is a better outcome
than a confident wrong answer produced to avoid stopping.
