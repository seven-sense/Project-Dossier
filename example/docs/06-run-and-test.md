# 06 Run and test

## Setup

| What | Value | Status |
|---|---|---|
| Python | 3.8 or newer is the guess; the sample's notebook kernel says 3.7.12 | UNVERIFIED (FN8) |
| Libraries | `opencv-python`, `face_recognition` (needs `dlib`, which compiles on install), `psutil`. NumPy is imported but not used | Versions to pin in `requirements.txt` |
| Hardware | A laptop with a webcam at index 0 | — |
| Data | `dataset/P<nn>.jpg`, one consented photo per person, one face each (K7). Never committed | — |

The run steps are in the [README](../README.md#run-it).

## Config

Every hard-coded value in the as-is, with its block. To-be: all of them in one `config.py`.

| Key | Default | Block | Why |
|---|---|---|---|
| `CAMERA_INDEX` | `0` | B1 | The built-in webcam |
| `PHOTOS_DIR` | `dataset/` | B2 | Next to the script |
| `SCALE` | `0.25` | B3, B7 | Speed ([ADR-001](05-decisions/ADR-001-downscale.md)) |
| `TOLERANCE` | `0.6` | B5 | Library default ([ADR-002](05-decisions/ADR-002-tolerance.md)) |
| `COOLDOWN_S` | `60` | B6 | No row per frame ([ADR-003](05-decisions/ADR-003-attendance-meaning.md)) |
| `CSV_PATH` | `attendance.csv` | B6 | Next to the script |
| `LOG_PATH` | `logs/flow.jsonl` | B8 | One file per run |

## Tests to write

None exist in the sample. These are the minimum the task asks for, plus one per contract (see the Test column in [03-contracts.md](03-contracts.md)).

| Test | Kind | What it checks |
|---|---|---|
| `test_enrolment.py::test_empty_folder_exits_1` | Empty input | No photos → `enrol_failed`, exit status 1, no traceback |
| `test_enrolment.py::test_photo_with_no_face_is_logged` | Broken input | A blank image → `enrol_skipped` with `faces_in_photo: 0` |
| `test_matcher.py::test_closest_wins` | Decision rule | Two known encodings both under the tolerance → the closer one is returned (fails on the as-is: FN1) |
| `test_contracts.py::test_k6_csv_header` | Contract | The CSV header is `id,time` |

The tests use synthetic encodings (random 128-float vectors) and blank or drawn images, never photos of people.

## Known traps

- **dlib install:** `pip install face_recognition` builds dlib from source and needs CMake and a C++ compiler. Allow 10–20 minutes the first time. UNVERIFIED on the session laptop.
- **Array layout:** the channel flip with a slice gives a non-contiguous array, which some newer dlib builds reject (FN5). UNVERIFIED; use `cv2.cvtColor`.
- **Camera busy:** if a video call has the camera, B1 step 1 fails. Close the call first.
- **CSV open in Excel:** on Windows, Excel locks the file and B6 can't append.
