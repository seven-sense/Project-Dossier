# 01 Problem

## Users

| Actor | What they do with it |
|---|---|
| Session lead | Starts the script before a lab session, stops it after, and reads `attendance.csv` |
| Attendee (P01–P04) | Enrolled once with a consented photo; walks past the camera |
| Administrator | Adds or removes enrolment photos and the ID map |

The sample's three diagrams name three different sets of users: "employees", "Student/Employee" and "Teacher/Admin" (finding FN6). This page is now the one list of actors; the other docs use it.

## Need

Taking a paper register in a small lab session costs a few minutes and is easy to forget. The session lead wants a list of who was there and when they arrived, without anyone signing anything.

## Rules

These are the rules the code should follow. The as-is code follows only the first two.

1. A person counts as **recognised** when their closest enrolled face is within the tolerance (0.6, see [ADR-002](05-decisions/ADR-002-tolerance.md)).
2. A recognised person is written to the CSV at most once per cooldown window (60 s, in memory).
3. **Present** means recognised at least once during the session. **To-be:** one row per person per session, kept across restarts ([ADR-003](05-decisions/ADR-003-attendance-meaning.md)). The as-is gives a new row whenever someone returns after more than 60 s, so the sample's CSV holds the same person twice, 13 minutes apart.
4. An unrecognised face is never written to the CSV.

## Success criteria

Targets, not measured yet. Each needs a small test with consented photos before it can be claimed.

| # | Criterion | Target | How to measure |
|---|---|---|---|
| SC1 | Correct marks | ≥ 95 % of 20 walk-pasts by enrolled people give the right ID | Script the 20 trials; compare the CSV with a hand list |
| SC2 | False accepts | 0 of 20 walk-pasts by non-enrolled volunteers are marked | The same trials with non-enrolled volunteers |
| SC3 | Time to mark | ≤ 2 s from facing the camera to the CSV row | `ts` of `frame_read` vs `attendance_marked` for one trace |
| SC4 | Frame rate | ≥ 8 FPS on the session laptop | `frame_timing` events in the flow log |

## Non-goals

- Spoofing: a printed photo of an enrolled person will probably be accepted. Out of scope for a lab register.
- More than one camera, or more than one room.
- Any network or cloud service. Everything stays on the laptop.
- Identifying people who are not enrolled.

## Constraints

- One laptop and its built-in webcam (camera index 0).
- Python 3. The sample's notebook kernel says 3.7.12; the version the script needs is UNVERIFIED (finding FN8).
- Biometric data (photos, encodings) never leaves the laptop and is never committed ([07-risks.md](07-risks.md)).
