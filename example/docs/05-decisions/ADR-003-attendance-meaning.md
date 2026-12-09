# ADR-003 What "attendance" means

**Status:** Proposed
**Blocks:** B6

## Context
The sample writes a row each time a recognised person appears more than 60 s after their last row. The cooldown is kept in memory. So one person who leaves and comes back gets two rows (the sample's CSV has exactly this, 13 minutes apart), and a restart marks everyone again (FN2). Nobody wrote down which behaviour was wanted.

## Options
| Option | For | Against |
|---|---|---|
| A. Every appearance after a 60 s cooldown, in memory (as-is) | Simple; shows comings and goings | Duplicates; a restart loses state; "present" is unclear |
| B. Once per person per session, stored in the CSV | Matches the rule in `01-problem.md`; survives restarts | Needs a session ID; the CSV gains a column |
| C. First and last sighting per person per session | Gives arrival and departure | More logic; still needs a session ID |

## Decision
Proposed: B. On start, B6 reads today's rows for the current session from the CSV, so a restart doesn't mark anyone twice. Waiting for the session lead's view before it's accepted.

## Consequences
- K6 gains a `session` column. The CSV header changes, so old files need a one-line migration note.
- The 60 s cooldown stays, but only as a guard against writing on every frame.
