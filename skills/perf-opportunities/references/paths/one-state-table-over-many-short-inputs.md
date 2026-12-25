# One state table over many short inputs

Problem: Many short inputs each run through the same table of states, byte by byte, until a final state is reached.

Search words: dfa, interleaved, lanes, automaton, table walk

## Versions

- **A**: one input after the other, with a test for a final state after each byte
- **B** `opus-097`: the same; equal quarters of the rows are stored once for all states, with a table of their places
- **C** `opus-097`: the same; equal quarters are stored once inside of each state, and the number of a state holds the four places
- **D** `ffmpeg-081`: one input after the other; final states lead to themselves, so the test comes only after every 4 bytes. Not if the bytes behind the end of an input may not be read.
- **E** `redis-116`: 8 inputs side by side, until the longest of them has ended. Not if the bytes behind the end of an input may not be read.
- **F** `redis-116`: 16 inputs side by side, until the longest of them has ended. Not if the bytes behind the end of an input may not be read.
- **G** `dpdk-079`: 8 inputs side by side; a place whose input has ended takes the next one at once. Not if the bytes behind the end of an input may not be read.
- **H** `dpdk-079` + `redis-116`: the same with 16 inputs. Not if the bytes behind the end of an input may not be read.

## Go straight to

- shape: inputs of equal length; size: a table of about 100 KB: **E** (`redis-116`). Gain over A 3.7-3.8x, B 6.2-6.3x, C 5.6-6.2x, D 2.9-3.1x, F 1.34-1.39x, G 1.39-1.42x, H 1.63-1.71x.
  - If the bytes behind the end of an input may not be read: **A**. Gain over B 1.61-1.71x, C 1.46-1.70x.
- shape: inputs of equal length; size: a table of some MB: **F** (`redis-116`). Gain over A 5.1-5.6x, B 8.5x, C 12x, D 4.3-4.7x, E 1.31-1.38x, G 1.39-1.46x, H 1.17-1.22x.
  - If the bytes behind the end of an input may not be read: **A**. Gain over B 1.53-1.66x, C 2.1-2.3x.
- shape: inputs of very different lengths, 4 to 400 bytes: **G** (`dpdk-079`). Gain over A 3.9-5.6x, B 5.3-7.1x, C 4.8-8.9x, D 3.9-5.6x, E 1.99-2.7x, F 2.2-3.9x, H 0.89-1.24x. Slower than H in "10,000 states, inputs of 4 to 400 bytes" (compiled with AVX-512).
  - If the bytes behind the end of an input may not be read: **A**. Gain over B 1.26-1.37x, C 1.22-1.68x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `state-table-of-a-pattern` if it is one text and the question is how the table looks.
- See the path `table-for-three-kinds-of-state` if the table has three axes.
- In D to H every final state must lead to itself for all bytes. D, G and H read up to 3 bytes behind the end of an input; E and F read on until the longest input of the group has ended. Let enough spare bytes follow the last input.
- G and H store results in the order in which inputs end, so each place must remember the number of its input.
- Tables for 200 and 10,000 states: plain rows 132 KB and 5.0 MB, B 62 KB and 2.7 MB, C 166 KB and 7.5 MB. B is for memory, not for speed.
- E and F take whole groups of 8 or 16 inputs, and G and H need at least 8 or 16 to begin with: handle the rest as in D.
