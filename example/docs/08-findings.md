# 08 Findings

Bugs and doc/code mismatches found while re-documenting. **They are recorded, not fixed**: fixing is optional in this task. Evidence is `file:line` in the sample (the sample stays outside this repo; nothing is quoted).

| ID | Finding | Kind | Evidence | Block | Fix (proposed) |
|---|---|---|---|---|---|
| FN1 | The matcher takes the **first** known face under the tolerance, not the closest. Similar faces can mark the wrong person | Bug | `execute.py:64-68` | B5 | Take the minimum distance ([B5](blocks/B5-matcher.md) step 2) |
| FN2 | The cooldown lives in memory, so a restart marks everyone again | Bug | `execute.py:38-39` | B6 | [ADR-003](05-decisions/ADR-003-attendance-meaning.md) |
| FN3 | The architecture diagram says the CSV has 5 columns; the code writes 2 | Doc/code mismatch | `architectur.md` vs `execute.py:22` | B6 | One schema in K6, with a test |
| FN4 | No `dataset/` folder → traceback at start-up, no clear message | Bug | `execute.py:28` | B2 | B2 step 1 |
| FN5 | The channel flip gives a non-contiguous array, which newer dlib builds may reject. UNVERIFIED (needs a run) | Possible bug | `execute.py:58` | B3 | `cv2.cvtColor` |
| FN6 | The three diagrams disagree with each other and the code: six blocks drawn, none in the code; the encoder appears only in the DFD; three different sets of users. All four Mermaid fences are left open | Doc/code mismatch | `dfd.md`, `sequence.md` vs `execute.py:92` | all | One block view, in `02-architecture.md`, with as-is and to-be labelled |
| FN7 | When the camera doesn't open, the script exits with status 0, so a scheduler sees success | Bug | `execute.py:44-46` | B1 | Exit status 1 (B1 step 1) |
| FN8 | No dependency list or Python version; NumPy is imported but unused | Missing | `execute.py:1-8` | — | Pinned `requirements.txt` |
| FN9 | `cpu_percent()` with no interval makes the first value meaningless, and a new `Process` object is made every frame | Bug (measurement) | `execute.py:88-89` | B8 | One `Process`, made once; ignore the first reading |
| FN10 | Enrolment silently uses only the first face in a photo and skips a photo with no face | Bug | `execute.py:31-35` | B2 | B2 step 2 logs `enrol_skipped` |
| FN11 | The log is plain text with no block, step, frame or run ID, and records no decisions: no distances, no "Unknown", no cooldown skips | Missing | `execute.py:84-92` | B8 | The flow log (K8) |
| FN12 | Real first names reach the CSV and the log, because the photo's file name is the person's name | Privacy | `execute.py:28-35` | B2, B6 | IDs, with the map kept outside the repo |

## What surprised me

The diagrams looked finished, so the first instinct was to trust them. Reading the code line by line showed that none of the six blocks they draw exists, and that the one decision that matters most (who is this?) is made by "first match", which no diagram shows. The flow log turned that from a guess into something you can see: trace `f-000530` shows a face rejected at distance 0.71, and the start-up trace shows why (P04's photo was skipped).
