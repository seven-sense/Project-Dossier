# B3 Face detector

**Responsibility (one sentence):** shrink the frame, convert it to RGB, and find the face boxes in it.
**Not responsible for:** saying whose face it is (B4, B5), or drawing (B7).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| `frame` + `trace` | B1 | K1 | `(480, 640, 3)` | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| `small_rgb` + `boxes` | B4 | K3 | `[(30, 90, 75, 45)]` |

## Steps
1. Resize the frame by `SCALE` and convert BGR to contiguous RGB.
2. Find the face boxes in the small frame and log `faces_found` with the count, including zero.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `SCALE` | `0.25` | Detection on a quarter-size frame is roughly 16 times less work, which keeps the loop near real time on a laptop CPU ([ADR-001](../05-decisions/ADR-001-downscale.md)) | As-is: a literal in lines 57–60. To-be: `config.py`, shared with B7 |

## State
None. Each frame is handled on its own.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| No face in the frame | The loop carries on | The same, but logged so the log explains a missed mark | `faces_found` with `faces: 0` |
| Array rejected by dlib (non-contiguous) | Crash, on some builds. UNVERIFIED (FN5) | Convert with `cvtColor`, which returns a contiguous array | `faces_found` with `error` |

## Log events
| event | when | fields |
|---|---|---|
| `faces_found` | step 2 | `counts.faces` |

## Code
As-is: sample `execute.py` lines 57–60. To-be: `src/detector.py`.

## Open questions
- At `SCALE = 0.25`, how far from the camera can a face be and still be found? Needs a test ([ADR-001](../05-decisions/ADR-001-downscale.md)).
