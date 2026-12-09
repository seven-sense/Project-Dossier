# B8 Telemetry

**Responsibility (one sentence):** time each frame, measure CPU and memory, and write every block's events to the flow log.
**Not responsible for:** deciding anything. If B8 is switched off, attendance still works.

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| Events | Every block | Event name, block, step, counts | `("match", "B5", 2, {"best_id": "P02"})` | Yes |
| Frame start and end times | The main loop | float seconds | `1763610302.101` | Yes |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Flow line | S2 flow log | K8 | see `logs/flow.sample.jsonl` |

## Steps
1. At the end of each frame, log `frame_timing` with the frame time, FPS, CPU % and memory.
2. Write each event from any block as one K8 line, adding `ts`, `app`, `run` and `trace`.
3. At exit, log `run_ended` with the number of frames and marks.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `LOG_PATH` | `logs/flow.jsonl` | One file per run, next to the code | As-is: `performance.log`, plain text, set in lines 11–15. To-be: `config.py` |
| `APP` | `attendance` | The `app` field of C9 | To-be: `config.py` |

## State
The run ID (`r-` + start time), the open log file, and one `psutil.Process` handle made once. (As-is: a new `Process` every frame, and `cpu_percent()` with no interval, so the first value means nothing. Finding FN9.)

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Log file can't be written | Crash | Print one warning and carry on without the log | — |

## Log events
| event | when | fields |
|---|---|---|
| `frame_timing` | step 1 | `counts.frame_ms`, `counts.fps`, `counts.cpu_pct`, `counts.rss_mb` |
| `run_ended` | step 3 | `counts.frames`, `counts.marked` |

## Code
As-is: sample `execute.py` lines 11–15 and 84–92, plain-text lines with no block, step or trace (finding FN11). To-be: `src/telemetry.py`.

## Open questions
- Is one `frame_timing` line per frame too many? At 10 FPS that's 36,000 lines an hour. Sampling every 10th frame may be enough.
