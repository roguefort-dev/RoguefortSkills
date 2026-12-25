# Cost needed again by the next stage

Problem: One stage decides the numbers of a block and adds up their cost; a later stage needs the cost of the same block.

Search words: rate-distortion, encoder

## Versions

- **A**: the later stage adds up the cost again
- **B** `x264-028`: the first stage hands its cost on together with what it belongs to; the later stage takes it if nothing has changed

## Go straight to

- rate: at most about half of the blocks change in between: **B** (`x264-028`). Gain over A 1.04-1.99x.
- rate: nearly every block changes in between: **A**. Gain over B 0.96-1.02x.
- Anything else: **B** (`x264-028`), the best over all measured cases without special needs. Gain over A 0.98-1.99x.

## Notes

- See the path `cost-of-a-block-of-levels` for the sum itself.
- Every change of the numbers or of the price table must drop the kept cost.
