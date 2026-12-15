# Task: general-resume

## Purpose

Build one or more general-purpose resume versions organized around focus areas (tracks) instead of a single job
description. Each focus produces its own resume version. Use when the user needs a resume for a career fair, a
general submission, or any situation where there is no specific job posting but there are thematic priorities.

## Inputs

- **Focus areas.** A list of focus slugs, each describing a theme the user wants to lead with (e.g.
  `DoD-AI-FrontEnd-Dev`, `Startups-ML-Infra`). At least one is required. If the user describes themes in words
  instead of slugs, convert them to short kebab-case slugs.
- `{resumes}/experience-inventory.md`. Required.
- Workspace canonical rules, if configured, and `{custom}/resume-rules.md`. Apply canonical precedence.
- Any user instructions about emphasis, what to lead with, or what to leave out (quote them into each version's
  `notes`).

Nothing else. Specifically not: a job posting, a job description, or memory from earlier sessions.

## Load

- [references/tailoring-guardrails.md](../references/tailoring-guardrails.md)
- [references/resume-format.md](../references/resume-format.md)

## Steps

1. Read the canonical workspace rules first when configured, then `resume-rules.md`. Apply both in precedence order.

2. For **each** focus area, produce a separate resume version:
   1. **Select.** From the inventory, pick the entries that best represent the focus. A focus slug is a
      thematic label, not a job title. Entries that demonstrate the theme (domain, technologies, scope, or
      deliverables) go first. Older or tangential entries compress before they disappear.
   2. **Order.** Within each role, put the bullets that serve the focus first. In the skills section, put the
      focus's tools first, but only tools the inventory supports.
   3. **Reword.** Use language consistent with the focus theme. Each reworded bullet keeps the meaning of its
      source: same scope, same numbers, same ownership level. If the focus's label would overstate the evidence
      ("led" for "contributed to"), keep the inventory's word.
   4. **Summary and headline.** Build these only from the bullets you kept for this focus. A summary claim needs
      the same `src` as the bullets it summarizes.
   5. **Attach sources.** Every summary sentence, bullet, and highlight carries `src`: the inventory IDs it comes
      from. Skills and education carry `src` when they assert something beyond the inventory's skills list.
   6. **Mark open questions.** If the focus implies something the inventory doesn't show, don't write it. Add it
      to `questions` for the user.

3. Write each version as a separate JSON file. Use the naming convention:

   `{resumes}/<focus-slug>/<CandidateName>-<focus-slug>-v<n>.json`

   Increment `v<n>` and never overwrite. Render the review Markdown and DOCX using
   [build-resume's review procedure](build-resume.md#review-docx).

## Output

One JSON (plus its `.md`, `.docx`, and `.verify.md`) per focus area, stored under `{resumes}/<focus-slug>/`.
Return to the main conversation: the file paths for each version, the focus slugs, the questions list for each,
and nothing else. The main conversation then runs [verify-resume](verify-resume.md) on each version.

## Never

- Add a number, title, date, team size, scope, tool, or outcome that isn't in the inventory or the user's words this
  session.
- Estimate or round a number into existence.
- Put compensation, target level, internal level codes, availability, or interview prep content in the resume.
- Produce more versions than the user asked for focus areas.
- Copy bullets from another company's tailored resume without re-checking their `src`.
- Use a focus slug that is longer than three words or contains spaces.
