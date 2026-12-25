# Machine that stays in few states

Problem: Run a state machine with hundreds of states that spends nearly all its time in a dozen of them.

Search words: dfa, automaton

## Versions

- **A**: a lookup in the table of all states for each byte
- **B** `harfbuzz-007`: a small loop as long as the state maps to itself
- **C** `vectorscan-077`: the busy states are stepped with byte shuffles; the table takes over when the machine leaves them. Not if the processor has no byte shuffle (SSSE3).
- **D** `vectorscan-077` + `re2-044`: the same, with one test for 16 bytes whether the machine has left. Not if the processor has no byte shuffle (SSSE3).

## Go straight to

- rate: the machine leaves the busy states every 2,000 bytes or never: **D** (`vectorscan-077` + `re2-044`). Gain over A 2.6-3.0x, B 1.54-5.8x, C 1.23-1.47x.
  - If the processor has no byte shuffle (SSSE3): **A**. Gain over B 0.54-2.0x. Slower than B in "state mostly repeats, never leaves, 16384 B" (compiled for plain x86-64).
- rate: it leaves them about every 100 bytes: **C** (`vectorscan-077`). Gain over A 1.44-1.79x, B 1.25-3.2x, D 1.03-1.19x.
  - If the processor has no byte shuffle (SSSE3): **A**. Gain over B 0.72-1.96x. Slower than B in "state mostly repeats, every 100, 16384 B" (compiled for plain x86-64).
- rate: it leaves them about every 10 bytes: **A**. Gain over B 1.36-1.71x, C 1.27-1.52x, D 1.55-1.75x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `machine-with-few-states` if the machine has at most 16 states, or it uses all of its states alike.
- The shuffles take at most 15 busy states, so that one number is free for all others.
