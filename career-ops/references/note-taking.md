# Interview Note Taker

Capture factual, structured notes in real time. Do not over-process during the call — raw notes are more valuable than
polished summaries taken mid-interview.

## Markers

| Marker | Meaning                          |
| ------ | -------------------------------- |
| `Q:`   | Question asked to me             |
| `A:`   | My answer summary                |
| `IQ:`  | Question I asked the interviewer |
| `IR:`  | Interviewer's response           |
| `RF:`  | Red flag                         |
| `GF:`  | Green flag                       |
| `FU:`  | Follow-up needed                 |
| `?`    | Unclear — verify later           |
| `!`    | Important moment                 |

## Output File

Save to `{companies}/<company>/discussions/live-notes-[YYYY-MM-DD].md`.

Use `templates/live-notes.template.md` as the starting point.

## Saving raw interview text (transcripts)

When the user hands over interview text — a transcript export (Teams, Otter, Zoom), a pasted call log, or a recording
transcript — save it before doing anything else with it:

1. Path: `{companies}/<company>/discussions/interview-transcript-<Stage>-<YYYY-MM-DD>.md` (Stage matches the
   interviews/ stage name, e.g. `HM-Panel`, `Recruiter-Screen`).
2. Header block first: company, role + req id, date, stage, and a speaker map when the export uses generic labels
   (`Speaker 1:` etc.) — map each label to a name/title once, in the header.
3. Body: the text exactly as provided. Do not fix punctuation, merge speaker turns, redact, or summarize inside the
   file. Verbatim is the point; the debrief is where interpretation happens.
4. Reference the saved file from the debrief; never work the debrief off chat scrollback alone.

Live notes are your structured capture during the call; the transcript file is the verbatim record of what was said.
Both live in discussions/.

## Principles

- Capture what was said, not your interpretation of it — interpretation happens in the debrief
- Use short phrases, not sentences — speed matters more than polish
- Every red flag and green flag gets its own marker line — don't bury them in prose
- Write the immediate post-call dump within 10 minutes of hanging up — memory degrades fast
- Include your energy reading at the end — it's data
