# Symbols through an arithmetic coder

Problem: Encode symbols of alphabets with 3 to 16 symbols with an adaptive arithmetic coder.

Search words: arithmetic coding, cdf, av1, range coder, cabac

## Versions

- **A**: the interval grows bit by bit, and a full byte is written at once; the chances are updated in two loops split at the symbol
- **B** `x264-094`: the shift is counted at once, and bytes are written in groups; the update as in A
- **C** `x264-094` + `volk-006`: the same, with one loop for the update and a select in it
- **D** `x264-094` + `volk-006`: the same, with the update in vectors
- **E** `x264-094` + `dolphin-163`: as B, with the state of the coder in local variables
- **F** `x264-094` + `dolphin-163` + `volk-006`: local variables, and one loop with a select
- **G** `x264-094` + `dolphin-163` + `volk-006`: local variables, and the update in vectors

## Go straight to

- size: any: **D** (`x264-094` + `volk-006`). Gain over A 1.52-4.9x, B 1.07-3.0x, C 1.08-2.4x, E 1.06-3.1x, F 1.07-2.5x, G 0.96-1.11x.

## Notes

- See the path `chances-moved-towards-a-symbol` if only the update of the chances is the question.
- See the path `raw-bits-in-an-arithmetic-coder` if bits with even chances are coded too.
- The vectors need tables with 16 places for each context; unused places hold zero and stay zero.
- A carry can run back over bytes that are already written.
