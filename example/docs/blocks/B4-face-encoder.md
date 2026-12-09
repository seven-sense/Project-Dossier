# B4 Face encoder

**Responsibility (one sentence):** turn each face box into a 128-number encoding.
**Not responsible for:** finding faces (B3) or comparing encodings (B5).

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| `small_rgb` + `boxes` | B3 | K3 | `[(30, 90, 75, 45)]` | Yes; an empty list is allowed |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| `encodings` | B5 | K4 | `[[-0.11, 0.08, …]]` |

## Steps
1. Encode every box in the order given and log `encoded` with the count. The output list has the same length and order as `boxes`, so B5 can pair them up.

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| (none) | — | The library's default model is used | — |

## State
None.

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| Empty `boxes` | Returns an empty list | The same | `encoded` with `encodings: 0` |
| Library returns fewer encodings than boxes | Boxes and names drift out of step, silently | Log the mismatch and drop the frame | `encoded` with `error` |

## Log events
| event | when | fields |
|---|---|---|
| `encoded` | step 1 | `counts.encodings` |

## Code
As-is: sample `execute.py` line 61. To-be: `src/encoder.py`.

## Open questions
- None yet.
