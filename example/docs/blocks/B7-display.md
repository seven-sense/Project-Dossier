# B7 Display

**Responsibility (one sentence):** show the camera picture with a box and label on each face, and turn the `q` key into a quit signal.
**Not responsible for:** any decision about who is present.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| `frame` | B1 | K1 | `(480, 640, 3)` | Yes |
| Match results | B5 | K5 | `{"id": "P02", "box": [30, 90, 75, 45], …}` | Yes; may be empty |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Window on screen | Session lead | Image | — |
| Quit signal | B1, B8 | bool | `True` |

## Steps
1. Multiply each box by `1 / SCALE` (4) to undo B3's downscale, and draw it with the ID or "Unknown".
2. If `q` was pressed, log `quit_pressed` and send the quit signal.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `SCALE` | `0.25` (shared with B3) | Must match B3, or boxes land in the wrong place (K3) | As-is: a separate literal `4` in the drawing code (lines 80–82). To-be: the same constant as B3 |

## State
The window, for the whole run.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| No display (run over SSH) | Crash | A `--headless` option that skips drawing | `quit_pressed` with `error` |

## Log events
| event | when | fields |
|---|---|---|
| `quit_pressed` | step 2 | `counts.frames` |

## Code
As-is: sample `execute.py` lines 80–82, 94–97 and 100. To-be: `src/display.py`.

## Open questions
- Should the label show the distance as well? Useful for tuning, but it shows a number people may misread as a score.
