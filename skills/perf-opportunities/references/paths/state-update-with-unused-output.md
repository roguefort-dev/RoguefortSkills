# State update with unused output

Problem: Run a state over data that is only absorbed: each step of the cipher changes the state and also makes an output that nobody reads.

Search words: keystream, aes, permutation, associated data

## Versions

- **A**: a call for each step that changes the state and returns the output
- **B** `opus-012`: a call for each step, to a second function that makes no output
- **C**: the step stands in the loop, and the output is worked out and thrown away. Not if the compiler cannot see into the step, as with assembly or a call into a library.
- **D**: the step stands in the loop; the output is not used, so the compiler leaves it out. Not if the compiler cannot see into the step, as with assembly or a call into a library.
- **E** `opus-012` + `sqlite-115`: the loop without the output, two steps in a turn. Not if the compiler cannot see into the step, as with assembly or a call into a library.
- **F** `opus-012` + `sqlite-115`: the loop without the output, four steps in a turn. Not if the compiler cannot see into the step, as with assembly or a call into a library.

## Go straight to

- size: a state of eight registers of 16 bytes: **D**. Gain over A 1.34-3.0x, B 1.05-2.7x, C 1.09-1.26x, E 1.00-1.11x, F 1.00-1.20x.
  - If the compiler cannot see into the step, as with assembly or a call into a library: **B** (`opus-012`). Gain over A 1.10-1.27x.
- size: a state of four words of 8 bytes: **D**. Gain over A 1.04-2.6x, B 1.08-2.3x, C 1.23-1.67x, E 0.97-1.12x, F 0.97-1.17x.
  - If the compiler cannot see into the step, as with assembly or a call into a library:
    - Compiled for plain x86-64: **A**. Gain over B 0.99-1.11x.
    - Compiled with AVX-512 allowed: **B** (`opus-012`). Gain over A 1.06-1.16x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `coordinate-nobody-reads-in-doublings` if the output is one coordinate of a point that is doubled again.
- Leaving the output out by hand took the same time as D.
- More steps in a turn gained nothing here.
- The state of eight registers was measured with AES instructions.
