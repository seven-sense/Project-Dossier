# 04 Flows

Each step is `B<n>.<step>`, numbered as in that block's doc. **Proves it with** is the log event that shows the flow happened.

| ID | Flow | Steps | Proves it with | Trace in the sample log |
|---|---|---|---|---|
| F1 | ... (main flow) | B1.1 → B2.1 → B3.1 | `...` | `...` |
| F2 | ... (error flow) | ... | `...` | `...` |
| F3 | ... (error flow) | ... | `...` | `...` |

## F1: ...

```mermaid
sequenceDiagram
  participant B1 as B1 ...
  participant B2 as B2 ...
  B1->>B2: K1 ... (event_name)
```

## F2: ...

```mermaid
sequenceDiagram
  participant B1 as B1 ...
```

## F3: ...

```mermaid
sequenceDiagram
  participant B1 as B1 ...
```
