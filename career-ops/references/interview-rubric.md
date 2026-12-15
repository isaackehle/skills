# Interview Rubric

Standard categories and descriptors for scoring interview performance. The user's private rules may override weights,
add categories, or change descriptors.

## Categories

### Technical Depth (weight: 1.0)

| Score | Descriptor |
|-------|------------|
| 5 | Demonstrates expert-level understanding; explains trade-offs, failure modes, and alternatives fluently; connects to production experience. |
| 4 | Strong command; answers technical follow-ups with concrete detail; shows awareness of edge cases and scale considerations. |
| 3 | Competent; answers core questions correctly; may need prompting for depth on follow-ups; knows the "what" but not always the "why." |
| 2 | Surface-level; relies on definitions or textbook answers; struggles with follow-ups; cannot connect to real decisions. |
| 1 | Unable to answer core technical questions; confuses concepts; no production relevance. |

### Communication (weight: 1.0)

| Score | Descriptor |
|-------|------------|
| 5 | Structures answers proactively (context → action → result → lesson); adapts depth to the interviewer; uses visual/verbal cues to confirm alignment. |
| 4 | Clear, concise, well-organized; answers the question asked; checks for understanding without over-explaining. |
| 3 | Understandable but meandering; sometimes answers a different question; occasional jargon without definition. |
| 2 | Hard to follow; rambles; misses the question; uses jargon that obscures rather than clarifies. |
| 1 | Incoherent; cannot articulate the work; interviewer must reconstruct the answer. |

### Problem-Solving (weight: 1.0)

| Score | Descriptor |
|-------|------------|
| 5 | Breaks down ambiguous problems systematically; identifies constraints and trade-offs; proposes multiple approaches; validates assumptions aloud. |
| 4 | Logical structure; identifies key constraints; explores at least one alternative; asks clarifying questions before solving. |
| 3 | Solves the happy path; may miss constraints or edge cases; one approach only; limited questioning. |
| 2 | Jumps to solution; misses the problem's core; cannot course-correct when prompted. |
| 1 | No visible process; guesses; gets stuck and cannot recover. |

### Role Fit (weight: 1.0)

| Score | Descriptor |
|-------|------------|
| 5 | Experience maps directly to the role's scope and level; answers show the exact behaviors the role needs; references relevant scale/domain. |
| 4 | Strong overlap; minor gaps in scope or domain; can articulate how experience transfers. |
| 3 | Relevant background but gaps in scope, level, or domain; transfer story needs work. |
| 2 | Tangential experience; cannot convincingly connect past work to role requirements. |
| 1 | No discernible overlap; answers suggest misunderstanding of the role. |

### Behavioral Alignment (weight: 1.0)

| Score | Descriptor |
|-------|------------|
| 5 | Stories demonstrate the org's stated values/leadership principles without prompting; shows ownership, collaboration, and learning from failure. |
| 4 | Clear behavioral signals; stories have ownership and reflection; aligns with most stated values. |
| 3 | Adequate stories; may lack reflection or ownership language; generic rather than specific. |
| 2 | Stories feel rehearsed or hollow; no clear ownership; cannot articulate what they learned. |
| 1 | No behavioral evidence; deflects; blames others; no growth signal. |

## Weights

Default: equal (1.0 each). The candidate's `{custom}/career-ops-rules.md` may specify different weights, e.g.:

```yaml
interview_rubric_weights:
  Technical Depth: 1.5
  Communication: 1.0
  Problem-Solving: 1.2
  Role Fit: 0.8
  Behavioral Alignment: 1.0
  Domain Expertise: 1.3   # custom category
```

Custom categories are allowed. They must have a descriptor table (1–5) and a weight.

## Bands

| Weighted Average | Band | Meaning |
|------------------|------|---------|
| ≥ 4.0 | Strong | Performing at or above target level; ready for next round or offer. |
| 3.0 – 3.9 | Solid | Competent; minor gaps; likely to pass with targeted prep. |
| 2.0 – 2.9 | Developing | Notable gaps; needs focused work before next round. |
| < 2.0 | Weak | Significant risk; consider withdrawing or major prep investment. |

## Priority Gaps

A category is a **priority gap** when:

- Its score is ≥1.0 below the role's expected score for that category (from the prep doc), OR
- Its score is ≤2 and its weight is ≥1.0.

Priority gaps appear first in the feedback list.
