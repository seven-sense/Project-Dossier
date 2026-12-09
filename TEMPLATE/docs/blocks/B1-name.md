# B1 <Name>

<!-- Copy this file once per block: docs/blocks/B<n>-<short-name>.md. -->

**Responsibility (one sentence):** ...
**Not responsible for:** ...

## Inputs
| Name | From | Shape / type | Example | Required? |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

## Outputs
| Name | To | Shape / type | Example |
|---|---|---|---|
| ... | ... | ... | ... |

## Steps
<!-- The decision rule in plain words, e.g. "pick the closest known face; accept if distance ≤ 0.6".
     Number from 1. Flows and log lines refer to these numbers. -->
1. ...

## Config
| Key | Default | Why this value | Where it is set |
|---|---|---|---|
| ... | ... | ... | ... |

## State
<!-- What it keeps between calls, and for how long: memory, file, what happens on restart. -->
...

## Errors
| Case | What happens now | What should happen | Log event |
|---|---|---|---|
| ... | ... | ... | ... |

## Log events
| event | when | fields |
|---|---|---|
| ... | step 1 | `counts....` |

## Code
<!-- src/<file>.py:<lines>, or "as-is: inline in the main loop, lines ..." -->
...

## Open questions
- ...
