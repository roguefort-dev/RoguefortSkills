# Line of a step in packed pairs

Problem: The line of each step of a program is stored as pairs of bytes (steps, difference of lines); find the lines of some steps.

Search words: line table, checkpoint, varint, debug info

## Versions

- **A**: each question adds up the pairs from the start
- **B**: the sum goes on from the last question; if the step lies before it, from the start
- **C** `oxc-090` + `kafka-075`: a sum for every 32nd pair is made at the first question, then a short walk
- **D** `v8-018`: the ends of all pairs are put into an array, found by halving. Takes more memory.
- **E** `cpython-035`: a table with the line of every step is made at the first question. Takes more memory.

## Go straight to

- use: one question for a function, or about ten if it has only a few dozen pairs: **A**. Gain over B 0.89-1.13x, C 0.73-4.9x, D 1.70-10x, E 1.84-46x. Slower than B in "30 pairs, 10 questions at random (for a function)" (compiled with AVX-512), C in "5000 pairs, one question (for a function)" (compiled with AVX-512).
- use: about ten questions for a function; size: hundreds of pairs or more: **C** (`oxc-090` + `kafka-075`). Gain over A 2.8-11x, B 2.1-7.9x, D 1.66-5.6x, E 6.6-32x.
- use: about a thousand questions for a function; size: up to hundreds of pairs: **E** (`cpython-035`). Gain over A 4.7-28x, B 1.84-23x, C 6.3-16x, D 2.4-4.1x.
  - If memory is tight: **B**. Gain over A 1.00-2.6x, C 0.37-3.6x. Slower than C in "300 pairs, 1,000 questions at random (for a function)" (compiled with AVX-512).
- use: about a thousand questions for a function; size: thousands of pairs; order: at random: **D** (`v8-018`). Gain over A 68-71x, B 46-49x, C 1.85-2.0x, E 2.1-2.2x.
  - If memory is tight: **C** (`oxc-090` + `kafka-075`). Gain over A 35-37x, B 25x.
- use: about a thousand questions for a function; size: thousands of pairs; order: step by step: **B**. Gain over A 5.8-6.0x, C 3.3-3.6x, D 2.1x, E 4.6-4.8x.
- Anything else: **C** (`oxc-090` + `kafka-075`), the best over all measured cases without special needs. Gain over A 0.20-37x. Slower than A in "30 pairs, one question (for a function)" (compiled with AVX-512).

## Notes

- See the path `line-of-a-text-position` if the lines are those of a text and its line breaks can be counted.
