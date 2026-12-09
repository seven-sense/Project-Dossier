# <Project name>

<!-- Copy this whole TEMPLATE/ folder into your new private repo (step E0). Fill in every "..." and <...>.
     Delete these comments when you're done. The checker treats "...", "—" and <...> as empty. -->

**What it does:** ...

**Why it exists:** ...

**Status of the code (as-is):** ... <!-- e.g. "one 300-line script, no tests, last run in March" -->

**My part:** ... <!-- team project? say what you wrote, and that your teammates agreed to this dossier -->

## Run it

```bash
# the exact commands, from a fresh clone to a running program; 5 or fewer if you can
...
```

## Read in this order

| # | File | What it answers |
|---|---|---|
| 1 | [docs/01-problem.md](docs/01-problem.md) | Who it's for, the rules, how we'd know it works |
| 2 | [docs/02-architecture.md](docs/02-architecture.md) | As-is and to-be; the block IDs used everywhere |
| 3 | [docs/blocks/](docs/blocks/) | One page per block |
| 4 | [docs/03-contracts.md](docs/03-contracts.md) | Every arrow: shape, example, test |
| 5 | [docs/04-flows.md](docs/04-flows.md) | Main flow and error flows, each step tied to a log event |
| 6 | [logs/flow.sample.jsonl](logs/flow.sample.jsonl) | The architecture, as it ran |
| 7 | [docs/05-decisions/](docs/05-decisions/) | Past decisions as ADRs |
| 8 | [docs/06-run-and-test.md](docs/06-run-and-test.md), [07-risks.md](docs/07-risks.md), [08-findings.md](docs/08-findings.md) | Run and test, risks, what you found |

## Layout

```text
README.md                 this file
REVIEW.md                 your reviewer's checklist (they fill it in on the PR)
docs/01-problem.md … 08-findings.md
docs/blocks/B<n>-<name>.md   one per block
docs/05-decisions/ADR-<nnn>-<slug>.md
src/                      your code, with comments that say why; src/flowlog.py writes the flow log
tests/                    at least: an empty input, a broken input, one contract test
logs/flow.sample.jsonl    a scrubbed flow log from one real run
requirements.txt          pinned versions
```
