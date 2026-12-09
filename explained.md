# The project dossier, in plain words

*For the grads. Read this first, then work from [README.md](README.md). This page explains the plan; README.md is the rulebook. If the two ever disagree, README.md wins, and please tell the mentor.*

## 1. The idea in one minute

You've built projects before: a college mini-project, a hackathon app, something for yourself. Most of them probably look like this: one long script that works, maybe a diagram drawn at the end for the report, no tests, and a few numbers in the code whose reasons you've forgotten.

In this task you take **one** of those projects and write it up the way a team in industry would, so that a stranger could pick it up, run it, trust it and change it. That write-up is called a **dossier**.

Think of a used car. The car runs. But a buyer wants the service book: what's inside, what each part does, what was replaced and why, what the warning lights mean, and a test drive. Your project is the car; the dossier is the service book; the teach-back is the test drive.

## 2. Why it matters

1. **For the assignment.** Spec Intelligence is built by five people working on separate parts. That only works if each part has a clear job and a clear contract with its neighbours, and if the logs can say what happened when something goes wrong. Here you practise all three on code you already know.
2. **For you.** Re-reading your own code with fresh eyes finds real bugs. In the worked example, the code picks the *first* face that's close enough instead of the *closest*, and none of its diagrams showed it. Writing the steps down did.
3. **For your next interview.** "Walk me through a project you built" is the most common interview question. After this task you have a three-minute answer, and you can handle the follow-ups.
4. **For the mentor.** It shows how you think about systems, separately from the assignment.

## 3. Words you'll meet

| Word | What it means | Everyday comparison |
|---|---|---|
| **Dossier** | The folder of documents that describes your project: problem, blocks, contracts, flows, log, findings | A car's service book |
| **Block** | One part of the system with one job, such as "find faces" or "write the CSV". IDs `B1`, `B2` … | One station on a factory line |
| **As-is / to-be** | As-is is what the code does **today**. To-be is how it **should** be split up. Label both; never draw the to-be and pretend it's the as-is | A photo of your room now, and the plan for tidying it |
| **Contract** | What one block hands to the next: the shape, an example, and a test that checks it. IDs `K1`, `K2` … | The agreed size of a box passed between two stations |
| **Arrow** | A line in the block diagram from one block to another. Every arrow is a contract | — |
| **Store** | A file or folder the system reads or writes, such as `attendance.csv`. IDs `S1` … | A shelf |
| **Context view** | The diagram of who and what is outside the system (users, a camera, another service) | The map of the streets around the factory |
| **C4** | A common way of drawing software at a few zoom levels: context, then the parts inside. We use the first two levels | Zooming in on a map |
| **Mermaid** | A way of writing diagrams as text, so they live in Markdown and in git | Describing a drawing in words that a program draws for you |
| **Sequence diagram** | A diagram of one flow, top to bottom in time: who sends what to whom | A comic strip of one event |
| **Flow** | One path through the blocks, such as "a known face gets marked" or "the camera is missing". IDs `F1` … | One journey through the factory |
| **Step** | A numbered line in a block's doc. `B5.2` means block B5, step 2 | One instruction in a recipe |
| **Flow log** | A log where every line says which block and which step wrote it | A delivery tracking page: "picked up, sorted, out for delivery" |
| **Run ID** | One ID per time the program starts (`r-20261120-0915`) | The date on the tracking page |
| **Trace ID** | One ID per unit of work: one frame, one request, one file (`f-000412`). Filter the log by it and you see that one item's journey | The parcel number |
| **C9** | The kit's log format ([INTERFACES.v0.md](../../INTERFACES.v0.md)). The flow log is C9 plus `run`, `trace`, `block` and `step` | — |
| **ADR** | Architecture decision record: one short page per decision, with the options you had and why you chose one | The note in the service book: "replaced the battery with a bigger one, because…" |
| **Finding** | A bug, or a place where the docs and the code disagree, with the file and line as evidence. IDs `FN1` … | A fault the mechanic wrote down |
| **Pseudonym / ID map** | People appear as `P01`, `P02`. The list of who is who stays on your laptop | Initials in a case study |
| **Deny-list** | Your local file of real names. The checker searches the dossier for them | A list of words that must not appear |
| **Teach-back** | Explaining it to someone else in three minutes, AI-off, then answering follow-ups | The test drive |

## 4. The plan in five stages

README.md numbers the steps E0–E9. They group into five stages:

```mermaid
flowchart LR
  A["1 Make it safe<br/>E0"] --> B["2 Understand it<br/>E1, E2"] --> C["3 Draw it<br/>E3, E4"] --> D["4 Specify and log it<br/>E5, E6"] --> E["5 Explain and check it<br/>E7–E9"] --> F["Review, fix, teach-back"]
```

| Stage | What you do | Why | Watch out for |
|---|---|---|---|
| **1. Make it safe** (E0) | New private repo, code copied in, TEMPLATE on top, personal data scrubbed, ID map and deny-list on your laptop | Once something is pushed, you can't take it back | Never commit photos or voice of real people, not even blurred |
| **2. Understand it** (E1, E2) | Run it; then list on paper every entry point, file, hard-coded number and library | You can only describe what you've actually looked at. Old diagrams lie | Do E2 **without AI**. This is where your mental model is built |
| **3. Draw it** (E3, E4) | Write the problem, then draw the as-is and the to-be blocks, on paper first | Blocks before code is the habit the assignment needs | Start from what the code does, not from what the report said it does |
| **4. Specify and log it** (E5, E6) | One doc per block; one row per arrow; add flow logging and run each flow once | Steps and contracts expose hidden decisions; the log proves the docs are right | Log decisions and their inputs (a distance, a threshold), not just timings |
| **5. Explain and check it** (E7–E9) | Comments that say why, tests, ADRs, risks, findings; run the checker; open the PR | Someone else must be able to run, trust and change it | Record bugs; you don't have to fix them |

## 5. The ten questions (R1–R10)

| Req | In plain words | Why we ask |
|---|---|---|
| R1 | Who is it for, and what counts as working? | Without rules and success criteria, "it works" means nothing |
| R2 | What does the code really do, and what should it look like? | Most project diagrams are wishes. Saying which is which is honest |
| R3 | What does each part take in, do and give out, and how does it fail? | Writing the steps is how hidden decisions get noticed |
| R4 | What exactly passes along each arrow? | Most bugs between teammates are two people assuming different shapes |
| R5 | What happens, step by step, for the main case and when things go wrong? | Error paths are where real systems break |
| R6 | Can the log alone tell the story? | When something fails in front of a user, the log is all you'll have |
| R7 | Could someone else run it, and understand why the code is the way it is? | A comment that says *why* outlives your memory |
| R8 | What's wrong with it? | Finding faults in your own work is a skill reviewers value most |
| R9 | Is anyone's personal data in it? | Projects about people carry their data. It must never leak |
| R10 | Can you explain it without help? | If you can't, the AI wrote it, not you |

## 6. How the flow log "replays" the architecture

Each line in the log names the block and step that wrote it. Filter the log by one trace ID, read only the `block` column, and you see the architecture in action. From the worked example:

```text
$ (filter the example's log by trace f-000412)
B1 2 frame_read
B3 2 faces_found
B4 1 encoded
B5 2 match              best_id P02, distance 0.41, tolerance 0.6
B6 2 attendance_marked
B8 1 frame_timing
```

That's flow F1 in `04-flows.md`, step for step. The checker tests this for every flow: if no trace in your log follows a flow's steps in order, either the docs or the code is wrong, and you've found something.

## 7. Why each rule

| Rule | Why |
|---|---|
| E2 and E4 are AI-off | An AI can describe your code. Only you doing it builds the picture in your head that R10 tests |
| As-is and to-be, labelled | The worked example's diagrams showed six blocks that didn't exist in the code. A diagram that pretends is the most common failure |
| Every arrow carries its contract ID | So the checker can match diagram and contracts, and so nobody can draw an arrow without saying what goes along it |
| `counts` holds only numbers and IDs | Free text in logs is where names and personal data leak |
| Findings, not fixes | The task is to understand and document. Fixing is optional, so it fits in four deep blocks |
| New commits, never force-push | The history of `redo` → fix is the evidence of learning |
| The dossier stays out of the kit's repo | Your project is yours. Only your scores, under your pseudonym, come back |
