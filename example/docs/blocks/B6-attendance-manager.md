# B6 Attendance manager

**Responsibility (one sentence):** decide whether a recognised person gets a new CSV row, and write it.
**Not responsible for:** recognising anyone (B5).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Match result | B5 | K5 | `{"id": "P02", "distance": 0.41, …}` | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Attendance row | S1 `attendance.csv` | K6 | `P02,2026-11-20T09:15:02+05:30` |

## Steps
1. Ignore `Unknown`. If this person was marked less than `COOLDOWN_S` seconds ago, log `cooldown_skip` and stop.
2. Append a row, remember the time, and log `attendance_marked`.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `COOLDOWN_S` | `60` | Stops one walk-past from writing a row on every frame. Why 60 and not the session length is not recorded ([ADR-003](../05-decisions/ADR-003-attendance-meaning.md)) | As-is: a literal at line 39. To-be: `config.py` |
| `CSV_PATH` | `attendance.csv` | Next to the script | As-is: a literal at line 18. To-be: `config.py` |

## State
`last_seen`: person ID → time of the last row, **in memory**. A restart forgets it, so everyone present is marked again (finding FN2). The sample's CSV already shows the same person twice, 13 minutes apart.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| CSV can't be written (open in Excel, disk full) | Crash | Log, keep running, retry on the next mark | `attendance_marked` with `error` |
| Restart during a session | Everyone is marked again | Per ADR-003: load today's rows on start | `cooldown_skip` |

## Log events
| event | when | fields |
|---|---|---|
| `cooldown_skip` | step 1 | `counts.id`, `counts.since_s`, `counts.cooldown_s` |
| `attendance_marked` | step 2 | `counts.id` |

## Code
As-is: sample `execute.py` lines 71–78 (the dictionary is set up at 38–39). To-be: `src/attendance.py`.

## Open questions
- What is a "session"? ADR-003 is still Proposed.
