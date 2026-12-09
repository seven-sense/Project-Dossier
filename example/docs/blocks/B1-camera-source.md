# B1 Camera source

**Responsibility (one sentence):** open the webcam, hand out one frame at a time with a trace ID, and release the camera on exit.
**Not responsible for:** resizing, colour conversion or anything about faces (B3).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Camera device | The laptop (OS) | Device index, int | `0` | Yes |
| Quit signal | B7 | bool | `True` after `q` is pressed | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| `frame` + `trace` | B3 | K1 | `trace="f-000412"`, `(480, 640, 3)` |

## Steps
1. Open camera `CAMERA_INDEX`. If it doesn't open, log `camera_open_failed` and exit with status 1. (As-is: prints a message and exits with status 0, so a scheduler thinks it worked. Finding FN7.)
2. Read one frame. Give it the next trace ID (`f-` + a 6-digit frame counter) and log `frame_read`. If the read fails, log `frame_read` with `error` set and stop the loop.
3. When B7 reports quit, release the camera and log `camera_released`.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `CAMERA_INDEX` | `0` | The built-in webcam on the session laptop | As-is: a literal at line 42. To-be: `config.py` |

## State
The open camera handle, for the whole run. The frame counter starts at 0 on every run, so trace IDs repeat across runs; `run` tells them apart.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| No camera, or it is in use | Prints a message, `exit()` with status 0 | Exit with status 1 and a message | `camera_open_failed` |
| A frame read fails mid-run | The loop breaks silently | Log it and shut down cleanly | `frame_read` with `error` |

## Log events
| event | when | fields |
|---|---|---|
| `camera_opened` | step 1, success | `counts.index` |
| `camera_open_failed` | step 1, failure | `counts.index`, `error` |
| `frame_read` | step 2 | `counts.w`, `counts.h` |
| `camera_released` | step 3 | `counts.frames` |

## Code
As-is: inline in the script, sample `execute.py` lines 42–55 and 99. To-be: `src/camera.py`.

## Open questions
- Does the laptop's camera need a warm-up of a few frames before faces are found reliably? UNVERIFIED.
