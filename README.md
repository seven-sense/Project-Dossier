# Task: the project dossier

**In one line:** take one project you have already built and re-document it the way a team in industry would: the problem, the building blocks and the contracts between them, the flows, commented code, and a flow log that replays the architecture. Then explain it in three minutes with the AI closed.

**Why it matters for you:** it's the habit the Spec Intelligence assignment needs (blocks with contracts before code, logs that explain behaviour, a whole system told in three minutes), practised on code you already know. It also shows the mentor how you think about systems. It uses the same loop as the media test: **requirement → step → evidence → review → fine-tune**.

**New to this?** [explained.md](explained.md) explains the same plan in plain words, with a glossary and the reason behind each step. **See it done:** [example/](example/README.md) is a worked dossier for a face-recognition attendance project.

**When:** weeks 1–2, beside the assignment (DEC-026, Q2). Project 1 is required; a second project in weeks 3–4 is optional.

| When | What |
|---|---|
| Week 1, day 1 | 30-min walkthrough of [example/](example/README.md) by the mentor |
| Week 1 | Steps E0–E4, in two 90-min deep blocks |
| Week 2 | Steps E5–E9, in two 90-min deep blocks → PR → peer review |
| Week 2, Friday | Teach-back (R10) at the Friday review |
| Weeks 3–4 (optional) | Project 2, starting from your project 1 feedback, and reviewing another grad's dossier (L3) |

## 1. Who does what

| Role | Does | Who |
|---|---|---|
| Author | Writes the dossier for their own project, opens the PR, fixes each `redo` | Each grad |
| Reviewer | Uses [REVIEW.md](TEMPLATE/REVIEW.md) on the PR, runs the README steps, checks 3 random log lines | Another grad, never yourself. The mentor pairs authors and reviewers |
| Mentor | Gives the week-1 walkthrough, scores the teach-back, confirms the rubric levels | Mentor |
| Checker owner | Keeps `dossier_check.py` working; closes G3 on changes to it | Co-developer |

## 2. Data and safety rules (read before step E0)

1. **Your dossier never goes into this repository.** It lives in your own private repo, or a folder in the cohort's private repo. Only your rubric scores, under your pseudonym, reach the kit.
2. **No employer code.** Internship, job or NDA code is not eligible, even if you wrote it (CLAUDE.md rule 3).
3. **No real people's data.** Projects that hold faces, names, attendance, marks or medical-style data get scrubbed in E0, before anything is shared. People become `P01`, `P02` …
4. **Biometric data is never committed, not even scrubbed.** That means photos of people, voice recordings, fingerprints and saved face encodings. Use synthetic data, public-domain samples, or describe the data without including it.
5. **The ID map (real name → P01) stays on your laptop**, outside the dossier. So does your deny-list file for the checker.
6. **No secrets.** API keys, passwords and `.env` files stay out. If one was ever in the project's history, start the new repo from a clean copy (E0), not a fork.
7. If a team project: document the whole system, mark your own part in the README, and get your teammates' OK first.

## 3. Choosing your project

| | Eligible | Not eligible |
|---|---|---|
| Source | College, personal or hackathon projects you wrote or co-wrote and may share with the cohort | Employer or internship code; anything under an NDA; a tutorial copied line for line |
| Size | 100–3,000 lines, with at least 3 blocks you can tell apart | Smaller: too little to decompose. Bigger: document one subsystem |
| State | It ran at some point, even if it doesn't now | Never ran |

Not sure? Ask the mentor before E0, not after.

## 4. Requirements: what a finished dossier shows

| ID | Requirement | You'll know it when… |
|---|---|---|
| R1 | The problem is framed | `01-problem.md` names the users, the need, the rules (e.g. what counts as "present"), 2–3 measurable success criteria and the non-goals |
| R2 | The block view is honest | `02-architecture.md` shows the **as-is** (what the code does) and the **to-be** blocks, each labelled; the block IDs are used everywhere |
| R3 | Every block is specified | One doc per block with Inputs, Outputs, Steps, Config, State and Errors filled in |
| R4 | Every arrow is a contract | `03-contracts.md` has a shape, a synthetic example and one test for each arrow |
| R5 | The flows are traced | The main flow and 2 error flows as sequence diagrams; each step names its log event |
| R6 | The log replays the architecture | `logs/flow.sample.jsonl` from one real run, with `run`, `trace`, `block` and `step`; filtering one `trace` gives the flow |
| R7 | The source explains itself | Comments give the *why* for every magic number and decision and tag block IDs; the README run steps work; tests exist |
| R8 | The findings are recorded | `08-findings.md` lists at least 3 bugs or doc/code mismatches, each with `file:line` evidence; 2–4 ADRs |
| R9 | It's safe | Section 2 holds; the checker's R9 scan is clean with your deny-list |
| R10 | You can tell it | A 3-minute AI-off walkthrough from the flow log, then 3 follow-up questions |

## 5. Steps (each serves the requirements shown)

| Step | Do this | Serves | AI |
|---|---|---|---|
| E0 | Pick the project (§3). Make a **new** private repo, copy the code in, copy [TEMPLATE/](TEMPLATE/) on top, and scrub the data (§2). Write your ID map and deny-list on your laptop, outside the repo | R9 | Off |
| E1 | Run it as-is and note what happens. If it can't run (hardware, missing data), write down exactly why in `06-run-and-test.md` | R7 | Allowed |
| E2 | Inventory **on paper**: entry points, files read and written, every hard-coded value, every external library | R2, R3 | **Off**: this builds your mental model |
| E3 | Write `01-problem.md` | R1 | Allowed, after your own first draft |
| E4 | Draw the as-is block view from E2, then the to-be view. First draft on paper | R2 | **Off** for the first draft |
| E5 | Block docs and contracts, from the template | R3, R4 | Allowed |
| E6 | Add flow logging with [TEMPLATE/src/flowlog.py](TEMPLATE/src/flowlog.py), run once per flow, and save the scrubbed `logs/flow.sample.jsonl`. Write `04-flows.md` against it | R5, R6 | Allowed |
| E7 | Comments that say why; the README; `06-run-and-test.md`; tests for an empty input, a broken input and one contract | R7 | Allowed |
| E8 | 2–4 ADRs for decisions already in the code; `07-risks.md`; `08-findings.md` | R8, R9 | Allowed |
| E9 | Run the checker (§6), fix the errors, open the PR, ask your reviewer | all | — |

**Refactoring is optional** (an L3 stretch). The required code changes are comments, logging and tests, so nobody has to rewrite a project to pass. Record bugs in `08-findings.md`; fixing them is optional too.

**Using AI where it's allowed:** you must still be able to explain every line (the R10 follow-ups are AI-off). Say in the PR description which files an AI drafted.

## 6. Record: the dossier, checked by `dossier_check.py`

Copy [TEMPLATE/](TEMPLATE/) into your repo. Its [README](TEMPLATE/README.md) shows the layout. Then run:

```bash
python3 -I <path to this kit>/plan/kit/tasks/project-dossier/dossier_check.py <your dossier>/ --deny ~/dossier-deny.txt
```

`~/dossier-deny.txt` is your local list of real names, one per line. The checker says where a name was found by its line number in that file, never the name itself, so its output is safe to paste into the PR.

The checker prints each error with its requirement and a code (for example `ERROR R4 contract-no-example: K4 has no example (docs/03-contracts.md:9)`), then a coverage table, and exits 1 until there are no errors. What it checks:

| Req | Rule |
|---|---|
| R1 | `01-problem.md` has Users, Need, Rules, Success criteria (2 or more) and Non-goals, each filled in |
| R2 | `02-architecture.md` has As-is and To-be sections and a Blocks table of `B<n>` IDs (at least 3). Every block is drawn in the to-be Mermaid diagram, and every `B<n>` drawn is in the table. One arrow per line |
| R3 | Each block has exactly one `docs/blocks/B<n>-<name>.md` titled `# B<n> …`, with Inputs, Outputs, Steps (numbered 1..n) and Errors filled in, and a Log events table |
| R4 | Every arrow's label starts with a contract ID (`-->|K1 frame|`). Each `K<n>` has one row in `03-contracts.md` whose From → To matches the arrow, with a shape, an example and a test; the test file exists |
| R5 | `04-flows.md` lists at least 3 flows (`F<n>`) with steps as `B<n>.<step>`, each step existing in its block doc, and a proving event from some block's Log events. At least 3 `sequenceDiagram`s |
| R6 | Every log line is JSON with `ts, app, run, trace, block, step, event, counts, duration_ms, error`. Each `block`/`step` exists, and each `event` is in that block's Log events. `counts` holds only numbers and IDs. **Every flow replays:** one `trace` in the log visits the flow's steps in order |
| R7 | README has a "Run it" section with commands; `06-run-and-test.md` exists; `src/`, `tests/test_*` and `requirements.txt` exist. A warning for any block no code comment names |
| R8 | `08-findings.md` has 3 or more findings, each with `file:line` evidence. 2 or more ADRs, each with Context, Options, Decision and Consequences |
| R9 | `07-risks.md` has a Privacy section. No photo, audio, video or saved-encoding files; no email addresses, phone numbers, API keys, `.env` files or deny-listed names in any text file. No code fence is left open |
| R10 | Not checked: the mentor scores the teach-back |

The checker checks that the parts agree with each other. It can't tell whether they're **true**: that's the reviewer's job (§7). `--docs-only` exists only for the kit's worked example, which ships no code.

## 7. Review

1. **Peer review on the PR.** Your reviewer copies [TEMPLATE/REVIEW.md](TEMPLATE/REVIEW.md) into a PR comment and:
   - runs your README steps on their laptop;
   - picks **3 random lines** in `flow.sample.jsonl` and checks each against its block doc;
   - opens one finding's `file:line` and checks it's real;
   - marks each requirement `ok` or `redo`, and scores dimensions 1–7 on the [rubric](../../../../evals/project-dossier-rubric.md).
2. **The checker** exits 0, and its output is pasted in the PR.
3. **Teach-back** at the week-2 Friday review (R10): 3 minutes AI-off from your flow log, then 3 follow-up questions. The mentor scores dimension 8 and confirms the rest.

## 8. Fine-tune

- Fix each `redo` in a **new commit on the same PR**. Never force-push; the history is the point.
- If a requirement seems wrong for your project, don't change it yourself. Say so in the PR, and the mentor decides (it goes in the decisions log).
- Project 2, if you do one, starts from your project 1 feedback. Say in its README which `redo` you're applying.

## 9. Optional: let an agent help

You can open your dossier repo in Claude Code and ask for help with E5–E8, for example: "Read `src/` and `docs/02-architecture.md`. List every hard-coded value with its line and the block it belongs to." The rules don't change: E2 and E4 stay AI-off, the agent never sees your ID map or deny-list, and you sign off every file. Say in the PR which files the agent drafted.

## Done when

- The checker exits 0 with your deny-list.
- Every requirement R1–R9 is `ok` in your reviewer's latest round.
- The teach-back is done, and the [rubric](../../../../evals/project-dossier-rubric.md)'s done rule holds: safety passes, no dimension is L0, and at least 5 of 8 are L2 or above.
