# Machine that fell behind

Problem: Bring a state machine up to date over a stretch of text that it has not seen, when a few line ends anywhere kill it.

Search words: automaton, dictionary, dfa, regex

## Versions

- **A**: the machine reads the whole stretch
- **B** `re2-002`: the machine stops when it is dead
- **C** `re2-002` + `vectorscan-023`: line ends in the last 256 bytes are counted first; enough of them prove that the machine is dead
- **D** `re2-002` + `vectorscan-023`: line ends in the whole stretch are counted first

## Go straight to

- rate: few stretches hold enough line ends to kill the machine: **A**. Gain over B 0.95-1.07x, C 0.87-1.18x, D 0.82-1.17x. Slower than C in "dead after 1, lines of 400, 100 bytes (22% dead): ns per stretch" (compiled with AVX-512), D in "dead after 3, lines of 400, 600 bytes (19% dead): ns per stretch" (compiled with AVX-512).
- rate: about half or more of the stretches kill it; shape: short lines, one to three line ends are enough: **C** (`re2-002` + `vectorscan-023`). Gain over A 1.34-617x, B 1.32-9.0x, D 0.98-14x.
- rate: half or more of the stretches kill it; shape: long lines, or a dozen line ends are needed: **D** (`re2-002` + `vectorscan-023`). Gain over A 2.2-59x, B 1.34-14x, C 0.79-13x. Slower than C in "dead after 1, lines of 400, 5000 bytes (100% dead): ns per stretch" (compiled for plain x86-64).
- Anything else: **D** (`re2-002` + `vectorscan-023`), the best over all measured cases without special needs. Gain over A 0.85-59x. Slower than A in "dead after 3, lines of 400, 100 bytes (0% dead): ns per stretch" (compiled for plain x86-64).

## Notes

- See the path `keys-that-match-a-pattern` if many short keys in sorted order are tested, not one text.
- See the path `machine-with-few-states` if every byte must go through the machine, and one step is slow.
- See the path `text-behind-the-last-possible-end` if every match ends with one of a few known bytes.
- The count is a proof only if the bytes kill the machine wherever they stand and whatever stands between them.
