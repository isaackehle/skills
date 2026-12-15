# Task: interview-score

## Purpose

Score the candidate's performance in an interview stage using a structured rubric. Produce a numeric score, category
breakdown, and actionable feedback for improvement. Run after debrief when the user wants to measure interview
performance or prepare for the next round.

## Inputs

- The debrief output from [debrief](debrief.md). Required.
- The live notes or transcript for the stage. Required.
- The prep doc for the stage (from [interview-prep](interview-prep.md)). Required.
- The role's scoring from [score-posting](score-posting.md) (for context on what the role values). Optional.

## Load

- [references/interview-rubric.md](../references/interview-rubric.md)
- [references/coaching-guardrails.md](../references/coaching-guardrails.md)

## Steps

1. Load the rubric categories from [interview-rubric.md](../references/interview-rubric.md). The standard categories
   are: Technical Depth, Communication, Problem-Solving, Role Fit, and Behavioral Alignment. The user's private rules
   may add, remove, or weight categories differently.
2. For each category, read the live notes and debrief alongside the rubric descriptors. Assign a score 1–5 with
   specific evidence (quote the note or transcript segment).
3. Compute the weighted total. The rubric defines weights; default is equal weights unless the profile overrides.
4. Map the total to a band: **Strong** (≥4.0), **Solid** (3.0–3.9), **Developing** (2.0–2.9), **Weak** (<2.0).
5. Write 3–5 specific, actionable feedback items: what to keep doing, what to adjust, and what to prepare for the
   next round. Each item ties to a rubric category and cites the evidence.
6. Note any category where the score is ≥1 point below the role's average expectation (from the prep doc or scoring).
   Flag these as priority gaps.

## Output

Write `{companies}/<company>/interviews/score-<stage>-<YYYY-MM-DD>.md`:

- Header: company, role, stage, date, interviewer(s) if known.
- Scorecard table: category, weight, score (1–5), evidence, rubric descriptor matched.
- Weighted total and band.
- Priority gaps (if any).
- Feedback list (3–5 items, each with category, observation, and concrete next action).
- Comparison to pre-interview role score (from score-posting): did interview performance raise or lower confidence?

Return to the main conversation: the scorecard path, the band, the priority gaps, and the feedback list.

## Never

- Score from memory or the debrief's recommendation alone. Evidence must come from the live notes or transcript.
- Invent a rubric category not in the loaded reference or the user's private rules.
- Give generic feedback ("be more confident," "study more"). Every item must cite a specific moment and suggest a
  specific practice.
- Share the numeric score or band with the employer. This is for the candidate only.
- Change the pipeline status. That is the debrief's job; this task only informs it.