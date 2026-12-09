# B5 Matcher

**Responsibility (one sentence):** for each encoding, find the closest enrolled person and accept them only if they are within the tolerance.
**Not responsible for:** deciding whether to write a row (B6).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| `known` | B2 | K2 | `[{"id": "P01", …}]` | Yes |
| `encodings` | B4 | K4 | `[[-0.11, 0.08, …]]` | Yes; may be empty |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| Match result | B6, B7 | K5 | `{"id": "P02", "distance": 0.41, "box": [30, 90, 75, 45]}` |

## Steps
1. Compute the distance from this encoding to every known encoding.
2. Take the **smallest** distance. If it is ≤ `TOLERANCE`, the result is that person: log `match` with the ID and distance.
3. Otherwise the result is `Unknown`: log `no_match` with the smallest distance, so a near miss can be seen later.

The as-is does something different in step 2: it walks the known list and takes the **first** person under the tolerance, not the closest. With two similar faces, the wrong person can be marked (finding FN1). The as-is also logs neither the distance nor the "Unknown" case.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| `TOLERANCE` | `0.6` | The library's default. Not tuned on our photos ([ADR-002](../05-decisions/ADR-002-tolerance.md)) | As-is: a literal at line 64. To-be: `config.py` |

## State
None. `known` is read-only after start-up.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| `known` is empty | Every face is "Unknown" | Can't happen in the to-be: B2 step 1 stops the run | `no_match` |
| Two people within the tolerance | The first in the list wins | The closest wins | `match` |

## Log events
| event | when | fields |
|---|---|---|
| `match` | step 2 | `counts.best_id`, `counts.distance`, `counts.tolerance` |
| `no_match` | step 3 | `counts.distance`, `counts.tolerance` |

## Code
As-is: sample `execute.py` lines 63–69. To-be: `src/matcher.py`.

## Open questions
- Should a second-best distance close to the best one be logged as "ambiguous"? It would help tune the tolerance.
