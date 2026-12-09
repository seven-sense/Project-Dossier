# 03 Contracts

One row per arrow in the [block view](02-architecture.md#to-be). An arrow's label starts with its contract ID, so the checker can match them. All examples are synthetic.

| ID | From → To | Shape | Example | Owner | Test |
|---|---|---|---|---|---|
| K1 | B1 → B3 | `frame`: BGR `uint8` array, H×W×3, plus `trace` (string) | `trace="f-000412"`, shape `(480, 640, 3)` | B1 | `tests/test_contracts.py::test_k1_frame_shape` |
| K2 | B2 → B5 | `known`: list of `{id: "P<nn>", encoding: float[128]}` | `[{"id": "P01", "encoding": [-0.09, 0.12, …]}]` | B2 | `tests/test_contracts.py::test_k2_ids_not_names` |
| K3 | B3 → B4 | `boxes`: list of `(top, right, bottom, left)` ints at ¼ scale | `[(30, 90, 75, 45)]` | B3 | `tests/test_contracts.py::test_k3_box_order_and_scale` |
| K4 | B4 → B5 | `encodings`: list of float[128], same order and length as `boxes` | `[[-0.11, 0.08, …]]` (128 values) | B4 | `tests/test_contracts.py::test_k4_same_length_as_boxes` |
| K5 | B5 → B6, B7 | `{id: "P<nn>" or "Unknown", distance: float, box: (t, r, b, l)}` | `{"id": "P02", "distance": 0.41, "box": [30, 90, 75, 45]}` | B5 | `tests/test_contracts.py::test_k5_unknown_has_distance` |
| K6 | B6 → S1 | CSV row `id,time`; `time` is ISO 8601 with offset (as-is: `Name,Time`, a real name and a local time) | `P02,2026-11-20T09:15:02+05:30` | B6 | `tests/test_contracts.py::test_k6_csv_header` |
| K7 | S3 → B2 | One image file per person, named `P<nn>.jpg`; exactly one face in it | `dataset/P03.jpg` (local only) | Administrator | `tests/test_enrolment.py::test_k7_bad_name_rejected` |
| K8 | B8 → S2 | One C9 flow line per event: `ts, app, run, trace, block, step, event, counts, duration_ms, error` ([INTERFACES C9](../../../../INTERFACES.v0.md#c9-log-line)) | see [logs/flow.sample.jsonl](../logs/flow.sample.jsonl) | B8 | `tests/test_contracts.py::test_k8_flow_line_fields` |

## Notes from the audit

- **K1:** B3 and B4 need RGB. The as-is flips channels with a slice, which gives a non-contiguous array that some newer dlib builds reject (finding FN5, UNVERIFIED). The to-be converts with `cv2.cvtColor`.
- **K3:** the ¼ scale is part of the contract. B7 multiplies the box by 4 to draw it. If B3's scale changes, B7 must change too, so the scale is a named constant shared by both ([ADR-001](05-decisions/ADR-001-downscale.md)).
- **K5:** the as-is passes only a name, no distance, and picks the **first** match under the tolerance, not the closest (finding FN1).
- **K6:** the sample's architecture diagram claims five columns (`Name, ID, Date, Time, Status`); the code writes two (finding FN3). This dossier decides on two columns, `id,time`, and ADR-003 may add a session column.
- **K2, K7:** the as-is uses the photo's file name as the person's name, so real names reach the CSV and the log. The to-be names photos by ID; the name ↔ ID map stays with the administrator, outside the repo.
