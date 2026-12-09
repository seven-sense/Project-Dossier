# 02 Architecture

This page is the **one source of truth for block IDs**. Every other file uses the IDs in the Blocks table.

## Context

<!-- Who and what is outside the system. External actors are E<n>. -->

```mermaid
flowchart LR
  E1([...]) -->|...| SYS[...]
```

## As-is

<!-- What the code does today, from your E2 inventory, not from old diagrams. Give line ranges.
     If the code already has these blocks, say so here and keep the to-be the same. -->

| Order | What happens | Lines |
|---|---|---|
| 1 | ... | ... |

## To-be

<!-- Blocks are B<n>, stores S<n>, external things E<n>. One arrow per line.
     Every arrow's label starts with its contract ID (K<n>), which has a row in 03-contracts.md. -->

```mermaid
flowchart LR
  B1[B1 ...] -->|K1 ...| B2[B2 ...]
  B2 -->|K2 ...| B3[B3 ...]
```

## Blocks

| ID | Block | Responsibility | As-is lines |
|---|---|---|---|
| B1 | ... | ... | ... |
| B2 | ... | ... | ... |
| B3 | ... | ... | ... |

## Stores

| ID | Store | Lifetime | Committed? |
|---|---|---|---|
| S1 | ... | ... | ... |
