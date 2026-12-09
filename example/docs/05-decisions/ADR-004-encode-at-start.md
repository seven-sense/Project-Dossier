# ADR-004 Re-encode the photos at every start

**Status:** Accepted (as-is)
**Blocks:** B2

## Context
The sample's diagrams show a "Face Database", but nothing is stored: B2 re-reads and re-encodes every photo on each start. With four people this takes under two seconds (synthetic estimate). Storing the encodings would make start-up faster, but an encoding is biometric data too.

## Options
| Option | For | Against |
|---|---|---|
| A. Re-encode at every start (as-is) | No second copy of biometric data; adding a photo just works | Start-up grows with the number of people |
| B. Cache the encodings in a file | Fast start-up for large groups | A second biometric store to protect, delete and keep in step with the photos |

## Decision
Keep A. The group is small, and one store of biometric data is easier to protect and delete than two.

## Consequences
- The architecture names the real store, S3 photos folder, instead of a "Face Database".
- Revisit if the group grows past about 50 people, or start-up passes 10 s.
