# 07 Risks

## Privacy

| Risk | Where | What this dossier does |
|---|---|---|
| Face photos are biometric personal data | S3 photos folder | Never committed, never copied into this dossier. Stays on the session laptop. Each person consents in writing and can ask for their photo to be deleted |
| Encodings are biometric data too | B2 memory | Kept in memory only ([ADR-004](05-decisions/ADR-004-encode-at-start.md)) |
| Real names in the CSV and log | As-is: file names become names (FN12) | To-be: photos are named by ID (`P01`); the name ↔ ID map stays with the administrator, outside the repo |
| A flow log copied into a shared repo | S2 | Only a scrubbed, synthetic `flow.sample.jsonl` is committed. The checker scans it for emails, phone numbers and the local deny-list of names |

## Security

- Anyone with the laptop can read the photos folder and the CSV. Use the laptop's disk encryption and a login password.
- A printed photo of an enrolled person will probably be accepted (a non-goal; see `01-problem.md`). Don't use this for anything that matters more than a lab register.

## Failure modes

| Failure | Effect | Seen in the log as |
|---|---|---|
| Wrong person marked (FN1) | A false attendance record | `match` with a distance close to the tolerance |
| Restart mid-session (FN2) | Everyone marked again | Two `attendance_marked` for one ID in one session |
| Photo skipped at enrolment (FN10) | That person is always "Unknown" | `enrol_skipped`, then only `no_match` |
| Camera missing | No session at all | `camera_open_failed` |

## Out of scope

Spoofing, more than one camera, cloud storage, and identifying people who aren't enrolled.
