# ADR-002 Match tolerance 0.6

**Status:** Accepted (as-is), to be tested
**Blocks:** B5

## Context
B5 accepts a person when the distance between two encodings is at most the tolerance. The sample uses 0.6, which is the face-recognition library's documented default. It was never checked on the photos and the camera this system uses. A lower tolerance means fewer false accepts and more "Unknown"s.

## Options
| Option | For | Against |
|---|---|---|
| A. 0.6, the library default (as-is) | No work; a widely used default | Not tuned; similar-looking people may be confused, made worse by FN1 |
| B. Tune on our own photos | A number that fits this camera and these people | Needs a small consented test set and an afternoon |

## Decision
A for now, with `no_match` and `match` both logging the distance (B5 steps 2 and 3), so a tuning test has data to start from. Revisit after the SC1 and SC2 trials.

## Consequences
- The flow log now shows near misses (for example 0.71 in trace `f-000530`), which the as-is never recorded.
- The tolerance is only meaningful once FN1 is fixed: with "first match" instead of "closest", a well-chosen tolerance can still pick the wrong person.
