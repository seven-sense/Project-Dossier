# 02 Architecture

This page is the **one source of truth for block IDs**. Every other file (block docs, contracts, flows, the flow log, code comments) uses the IDs in the Blocks table below.

## Context

```mermaid
flowchart LR
  E1([Session lead]) -->|starts, reads CSV| SYS[Attendance system on one laptop]
  E2([Attendee]) -->|face in view| SYS
  E3([Administrator]) -->|enrolment photos, ID map| SYS
```

Nothing leaves the laptop. There is no network call.

## As-is

What the code does today. The sample's `execute.py` has **no functions**: everything below runs in one script, top to bottom, then one `while` loop.

| Order | What happens | Lines |
|---|---|---|
| 1 | Imports, a timing helper, the CSV header | 1–22 |
| 2 | Enrolment: read every photo in `dataset/`, encode the first face, use the file name as the person's name | 24–35 |
| 3 | Cooldown dictionary set up in memory | 38–39 |
| 4 | Open camera 0; on failure print and `exit()` | 42–46 |
| 5 | Loop: read frame → downscale → detect → encode → match → cooldown → write row → draw → time the frame | 48–97 |
| 6 | Release the camera, close windows | 99–100 |

The sample's own `architectur.md` shows six software blocks and five CSV columns. Neither exists in the code (findings FN3 and FN6). The blocks below are the **to-be** view, with the as-is lines each block would be cut from.

## To-be

```mermaid
flowchart LR
  S3[(S3 photos folder)] -->|K7 photo files| B2[B2 Enrolment]
  B1[B1 Camera source] -->|K1 frame| B3[B3 Face detector]
  B2 -->|K2 known encodings| B5[B5 Matcher]
  B3 -->|K3 face boxes| B4[B4 Face encoder]
  B4 -->|K4 encodings| B5
  B5 -->|K5 match result| B6[B6 Attendance manager]
  B5 -->|K5 match result| B7[B7 Display]
  B6 -->|K6 attendance row| S1[(S1 attendance.csv)]
  B8[B8 Telemetry] -.->|K8 flow event| S2[(S2 flow log)]
```

B8 receives events from every block. Those dotted edges are left out to keep the diagram readable; every block logs through B8 using the K8 shape.

## Blocks

| ID | Block | Responsibility | As-is lines |
|---|---|---|---|
| B1 | Camera source | Opens the camera, yields frames with a trace ID, releases it on exit | 42–55, 99 |
| B2 | Enrolment | Turns the photos folder into (person ID, encoding) pairs at start-up | 24–35 |
| B3 | Face detector | Downscales the frame and finds face boxes | 57–60 |
| B4 | Face encoder | Turns each box into a 128-number encoding | 61 |
| B5 | Matcher | Picks the closest known encoding; accepts or rejects it against the tolerance | 63–69 |
| B6 | Attendance manager | Applies the cooldown rule and appends a row | 71–78 |
| B7 | Display | Draws boxes and labels; handles the quit key | 80–82, 94–97, 100 |
| B8 | Telemetry | Frame time, FPS, CPU, memory; writes every flow event | 11–15, 84–92 |

## Stores

| ID | Store | Lifetime | Committed? |
|---|---|---|---|
| S1 | `attendance.csv` | Appended for ever; never rotated | No. A synthetic sample only |
| S2 | `logs/flow.jsonl` | One file per run | No. A scrubbed `logs/flow.sample.jsonl` only |
| S3 | `dataset/` photos folder | Until the administrator removes a photo | **Never** (biometric data) |
