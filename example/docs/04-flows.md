# 04 Flows

Each flow is a path through the blocks. A step is written `B<n>.<step>`, using the step numbers in that block's doc. The **Proves it with** event is the log line that shows the flow happened. Filter [logs/flow.sample.jsonl](../logs/flow.sample.jsonl) by the trace in the last column to see it.

The sample log is an excerpt: start-up, 4 of the 9,870 frames of a 16-minute run, and shutdown, plus two failed starts.

| ID | Flow | Steps | Proves it with | Trace in the sample log |
|---|---|---|---|---|
| F1 | Known person marked | B1.2 → B3.2 → B4.1 → B5.2 → B6.2 → B8.1 | `attendance_marked` | `f-000412` |
| F2 | Known person within the cooldown | B1.2 → B3.2 → B4.1 → B5.2 → B6.1 | `cooldown_skip` | `f-000413` |
| F3 | Unknown face | B1.2 → B3.2 → B4.1 → B5.3 | `no_match` | `f-000530` |
| F4 | Start-up failure: no photos folder | B2.1 | `enrol_failed` | `s-0921` |
| F5 | Start-up failure: no camera | B2.3 → B1.1 | `camera_open_failed` | `s-0922` |
| F6 | Normal shutdown | B7.2 → B1.3 → B8.3 | `run_ended` | `q-0915` |

F1 is the main flow. F4 and F5 are the error flows. F3 is worth reading in the log: at start-up, P04's photo was skipped because no face was found in it (`enrol_skipped`, trace `s-0915`). So when P04 walks past later, the only possible result is `no_match`. The as-is would have given no sign of either.

## F1 and F2: a known person, then the same person again

```mermaid
sequenceDiagram
  participant B1 as B1 Camera
  participant B3 as B3 Detector
  participant B4 as B4 Encoder
  participant B5 as B5 Matcher
  participant B6 as B6 Attendance
  participant B8 as B8 Telemetry
  B1->>B3: K1 frame f-000412 (frame_read)
  B3->>B4: K3 1 box (faces_found)
  B4->>B5: K4 1 encoding (encoded)
  B5->>B6: K5 P02, 0.41 (match)
  alt not seen in the last 60 s
    B6->>B6: append row (attendance_marked)
  else seen less than 60 s ago (F2, frame f-000413)
    B6->>B6: skip (cooldown_skip)
  end
  B8->>B8: frame_timing
```

## F3: an unknown face

```mermaid
sequenceDiagram
  participant B1 as B1 Camera
  participant B3 as B3 Detector
  participant B4 as B4 Encoder
  participant B5 as B5 Matcher
  B1->>B3: K1 frame f-000530 (frame_read)
  B3->>B4: K3 1 box (faces_found)
  B4->>B5: K4 1 encoding (encoded)
  B5->>B5: closest distance 0.71 > 0.6 (no_match)
  Note over B5: B6 ignores "Unknown"; B7 draws the label "Unknown"
```

## F4: start-up with no photos folder

```mermaid
sequenceDiagram
  participant Lead as Session lead
  participant B2 as B2 Enrolment
  participant B8 as B8 Telemetry
  Lead->>B2: start the script
  B2->>B2: dataset/ missing (enrol_failed)
  B2->>B8: event
  B2-->>Lead: message, exit status 1
  Note over B2: As-is: a FileNotFoundError traceback (FN4)
```

## F5: start-up with no camera

```mermaid
sequenceDiagram
  participant Lead as Session lead
  participant B2 as B2 Enrolment
  participant B1 as B1 Camera
  Lead->>B2: start the script
  B2->>B2: 3 people enrolled (enrol_done)
  B2->>B1: open camera 0
  B1->>B1: open fails (camera_open_failed)
  B1-->>Lead: message, exit status 1
  Note over B1: As-is: exit status 0, so a scheduler sees success (FN7)
```

## F6: normal shutdown

```mermaid
sequenceDiagram
  participant B7 as B7 Display
  participant B1 as B1 Camera
  participant B8 as B8 Telemetry
  B7->>B7: q pressed (quit_pressed)
  B7->>B1: quit
  B1->>B1: release (camera_released)
  B1->>B8: quit
  B8->>B8: totals (run_ended)
```
