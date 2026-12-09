# Face-recognition attendance: worked example dossier

> **Status: draft. Not to be shared outside the mentor until the sample's author agrees (DEC-026, Q3).**
> This is the mentor's worked example for the [project dossier task](../README.md). It re-documents a grad's past project, here called "the sample". It is **docs only**: no code and no data from the sample are copied. People appear as P01–P04. Every timestamp and number in the flow log is synthetic.

**What it does:** a laptop webcam watches a doorway. When it recognises an enrolled person, it writes their ID and the time to a CSV file, at most once a minute per person.

**Why it exists:** to take attendance in a small lab session without a paper register.

**Status of the code (as-is):** one 100-line Python script with no functions, three diagrams drawn afterwards, no README, no tests. It runs on a laptop with a webcam and a folder of enrolment photos. See [08-findings.md](docs/08-findings.md) for what re-documenting found.

## Run it

The sample has no dependency list, so these steps are the **to-be** run book. They are UNVERIFIED until someone runs them (see [06-run-and-test.md](docs/06-run-and-test.md)).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # to write: opencv-python, face_recognition, psutil, pinned
mkdir -p dataset && cp ~/consented-photos/P0*.jpg dataset/   # local only, never committed
python3 src/attendance.py                # press q to quit
cat attendance.csv logs/flow.jsonl
```

## Read in this order

| # | File | What it answers |
|---|---|---|
| 1 | [docs/01-problem.md](docs/01-problem.md) | Who it's for, what "present" means, how we'd know it works |
| 2 | [docs/02-architecture.md](docs/02-architecture.md) | The as-is (one loop) and the to-be (8 blocks); the block IDs used everywhere |
| 3 | [docs/blocks/](docs/blocks/) | One page per block: inputs, outputs, steps, config, state, errors, log events |
| 4 | [docs/03-contracts.md](docs/03-contracts.md) | Every arrow in the block view: shape, example, test |
| 5 | [docs/04-flows.md](docs/04-flows.md) | Five flows as sequence diagrams, each step tied to a log event |
| 6 | [logs/flow.sample.jsonl](logs/flow.sample.jsonl) | The architecture, as it ran (synthetic) |
| 7 | [docs/05-decisions/](docs/05-decisions/) | Four past decisions written down as ADRs |
| 8 | [docs/06-run-and-test.md](docs/06-run-and-test.md), [07-risks.md](docs/07-risks.md), [08-findings.md](docs/08-findings.md) | How to run and test it, what could go wrong, what we found |

## Check it

```bash
python3 -I plan/kit/tasks/project-dossier/dossier_check.py plan/kit/tasks/project-dossier/example/ --docs-only
```

`--docs-only` is allowed here because the example ships no code (Q3). A grad's dossier is checked without it, so `src/`, `tests/` and `requirements.txt` must exist.

## Replay the architecture from the log

```bash
python3 -I -c "import json,sys; [print(r['block'], r['step'], r['event']) for r in map(json.loads, open(sys.argv[1])) if r['trace']==sys.argv[2]]" \
  plan/kit/tasks/project-dossier/example/logs/flow.sample.jsonl f-000412
```

That prints B1 2 → B3 2 → B4 1 → B5 2 → B6 2 → B8 1: flow F1, one known face from camera to CSV.
