# Taps of a signal delayed twice

Problem: A signal goes through a fixed delay and then a second delay line, and several outputs (taps) read that second line, half of them with the opposite sign.

Search words: reverb, ring buffer, modulo

## Versions

- **A**: three rings: the signal, the delayed copy, and the opposite of it worked out by its own expression
- **B** `faust-064`: no ring for the delayed copy: the first ring is read further back
- **C** `faust-002`: no ring for the opposite signal: the tap is subtracted
- **D** `faust-064` + `faust-002`: one ring only, sample by sample, the place masked for each tap
- **E** `faust-064` + `faust-002` + `kfr-043`: one ring; the block is written first, then tap after tap is added in at most two straight runs
- **F** `faust-064` + `faust-002` + `skia-123`: one ring whose begin stands a second time behind its end, so each tap is one straight run

## Go straight to

- size: any: **E** (`faust-064` + `faust-002` + `kfr-043`). Gain over A 1.62-5.4x, B 1.57-4.5x, C 1.43-4.1x, D 1.31-4.6x, F 0.69-1.65x. Slower than F in "3000 samples, then 16 taps within 200, blocks of 64" (compiled with AVX-512).
- size: any; use: memory counts (fewest KB): **D** (`faust-064` + `faust-002`). Gain over A 2.0-2.5x, B 2.0x, C 1.00-1.50x, E 1.00x, F 1.02-6.0x.

## Notes

- See the path `many-delay-lines-with-feedback` if the lines feed back into each other.
- See the path `fixed-delay-with-feedback` if the output goes back into the delay.
- The sign of a zero may differ.
- E and F need the whole block of input before the first output: not if the output is fed back within a block.
- The ring must hold the longest delay and one block more. The second copy in F must be at least as long as a block.
