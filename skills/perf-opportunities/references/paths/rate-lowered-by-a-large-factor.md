# Rate lowered by a large factor

Problem: Lower the sample rate by a whole factor of 4 to 64 without folding high tones back.

Search words: decimation, polyphase, cic, fir, half-band

## Versions

- **A** `kfr-056`: one steep filter at the high rate; only the outputs that are kept are computed
- **B** `r8brain-001`: halved again and again: one short filter with a wide passage for all early steps, the steep one last
- **C** `r8brain-001` + `r8brain-010`: the same, but each early step has the shortest filter that is enough at its place
- **D** `kfr-055`: a block is transformed, its upper part is cut off, and a shorter inverse transform gives the output. Not if the output must follow the input without a long delay (live sound).
- **E** `kfr-055`: the same with a transform of twice the length. Not if the output must follow the input without a long delay (live sound).

## Go straight to

- rate: down by 4: **B** (`r8brain-001`). Gain over A 3.0-5.1x, C 0.99-1.00x, D 1.50-2.4x, E 1.40-2.2x. With a single early step both chains have the same filters.
- rate: down by 8 to 64: **C** (`r8brain-001` + `r8brain-010`). Gain over A 3.6-12x, B 1.03-1.69x, D 1.78-5.4x, E 1.54-5.0x.
- Anything else: **C** (`r8brain-001` + `r8brain-010`), the best over all measured cases without special needs. Gain over A 3.0-12x.

## Notes

- See the path `rate-raised-by-a-power-of-two` if the rate rises.
- See the path `signal-split-into-two-bands` if both the low and the high band are wanted, each at half the rate.
- The chains and the transforms need a factor that is a power of two. For another factor, split off the powers of two and use the steep filter for the rest.
- The transform was a plain one of radix 2; a good library is faster, so its loss is at most the one shown.
- Means of whole blocks before the steep filter are faster still, but leave folded tones only 9 to 12 dB down: not for sound.
- Not exactly the same result: within what the filters leave of tones that must go: at least 100 dB below the tone, a little different for each version.
