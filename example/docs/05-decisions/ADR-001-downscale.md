# ADR-001 Downscale frames to ¼ before detection

**Status:** Accepted (as-is; reconstructed while re-documenting, 2026-11-20)
**Blocks:** B3, B7

## Context
Face detection on a full 640×480 frame is slow on a laptop CPU. The sample shrinks every frame to a quarter of its width and height before looking for faces (`SCALE = 0.25`), and B7 scales the boxes back up by 4 to draw them. The reason isn't written anywhere in the sample.

## Options
| Option | For | Against |
|---|---|---|
| A. Full size | Finds small and distant faces | Roughly 16 times the pixels, so likely well under the SC4 frame-rate target |
| B. ¼ size (as-is) | Fast; near real time | Faces far from the camera may be too small to find |
| C. ½ size | A middle point | Not measured |

## Decision
Keep B for now: ¼ size. Make `SCALE` one named constant used by both B3 and B7, so they can't drift apart (contract K3).

## Consequences
- People must come within a short distance of the camera. How short is UNVERIFIED; measure it with SC1's trials and write it in `06-run-and-test.md`.
- If SC1 fails because faces are missed, try option C before anything else.
