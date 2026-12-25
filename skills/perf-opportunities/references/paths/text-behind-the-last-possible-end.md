# Text behind the last possible end

Problem: A state machine reads a text and reports matches; every match ends with one of a few known bytes.

Search words: dfa, memrchr, automaton, last occurrence, prefilter

## Versions

- **A**: the machine reads the whole text
- **B** `harfbuzz-006`: the text is searched for the end bytes first, and skipped if it has none
- **C** `vectorscan-019`: the last end byte is searched from behind, byte by byte; the machine stops there
- **D** `vectorscan-019`: the same, 16 bytes at a time

## Go straight to

- hits: no end byte in the text: **B** (`harfbuzz-006`). Gain over A 6.9-56x, C 15-100x, D 0.88-1.48x. Slower than D in "400 bytes, no end byte: ns per byte" (compiled for plain x86-64).
- hits: the last end byte lies in the first half of the text: **D** (`vectorscan-019`). Gain over A 1.81-8.5x, B 1.83-8.6x, C 1.95-15x.
- hits: end bytes occur up to the last tenth of the text: **A**. Gain over B 1.00-1.17x, C 0.97-1.13x, D 0.91-1.02x.
- Anything else: **D** (`vectorscan-019`), the best over all measured cases without special needs. Gain over A 0.98-56x.

## Notes

- See the path `machine-that-fell-behind` if a few line ends anywhere kill the machine.
- See the path `machine-with-few-states` if any byte can end a match.
- This holds only if the machine can report nothing without one of these bytes. Work out the set from the machine.
- If the text goes on in a next piece, the state at the end of the text is needed, and the rest must be read after all.
- Searching from behind byte by byte was often slower than reading the whole text.
- Measured with texts of 40 bytes to 16 KB.
