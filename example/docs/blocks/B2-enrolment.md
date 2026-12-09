# B2 Enrolment

**Responsibility (one sentence):** at start-up, turn the photos folder into a list of (person ID, encoding) pairs.
**Not responsible for:** taking or storing photos (the administrator), or matching (B5).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Photo files | S3 photos folder | K7 | `dataset/P03.jpg` | Yes, at least one |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| `known` | B5 | K2 | `[{"id": "P01", "encoding": [-0.09, 0.12, …]}]` |

## Steps
1. Check that `PHOTOS_DIR` exists and holds at least one image. If not, log `enrol_failed` and exit with status 1. (As-is: crashes with a `FileNotFoundError` traceback. Finding FN4.)
2. For each photo, take the ID from the file name and find the faces. If there is exactly one face, encode it and log `enrolled`. If there are none or more than one, skip the photo and log `enrol_skipped` with the face count. (As-is: uses the first face silently and skips a face-less photo without a word. Finding FN10.)
3. Log `enrol_done` with the number of people enrolled.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `PHOTOS_DIR` | `dataset/` | Next to the script, so the session lead doesn't have to type a path | As-is: a literal at line 24. To-be: `config.py` |

## State
`known` is kept in memory for the whole run and rebuilt from the photos on every start ([ADR-004](../05-decisions/ADR-004-encode-at-start.md)). Nothing is written to disk.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Folder missing | Traceback, exit status 1 | Clear message, exit status 1 | `enrol_failed` |
| Photo with no face | Skipped silently | Skipped and logged | `enrol_skipped` |
| Photo with two faces | First face used silently | Skipped and logged, so nobody is enrolled under the wrong face | `enrol_skipped` |
| File name is a real name | Used as the ID; reaches CSV and log | Rejected unless it matches `P<nn>` | `enrol_skipped` |

## Log events
| event | when | fields |
|---|---|---|
| `enrol_failed` | step 1 | `counts.photos`, `error` |
| `enrolled` | step 2, one face | `counts.id`, `counts.faces_in_photo` |
| `enrol_skipped` | step 2, zero or 2+ faces, or a bad name | `counts.id`, `counts.faces_in_photo` |
| `enrol_done` | step 3 | `counts.known`, `counts.skipped` |

## Code
As-is: sample `execute.py` lines 24–35. To-be: `src/enrolment.py`.

## Open questions
- How many photos per person give a stable encoding? One is what the sample uses.
