# Machine with few states

Problem: Run a small state machine over a text, one step for each byte.

## Versions

- **A**: a table with 256 entries for each state; the state is a 16-bit number
- **B** `haproxy-096`: the same table; the state is a full machine word
- **C** `re2-041`: bytes are mapped to classes first, so the table is narrower
- **D** `re2-041` + `haproxy-096`: classes, and the state is a full machine word
- **E** `re2-042`: one 64-bit word for each byte value holds the next state of up to ten states; a step is a load and a shift
- **F** `vectorscan-093`: the next states for each byte value are a vector of 16; a step is a byte shuffle. Not if the processor has no byte shuffle (SSSE3).

## Go straight to

- size: up to 10 states: **E** (`re2-042`). Gain over A 3.5-6.1x, B 3.3-6.0x, C 4.0-7.1x, D 4.0-7.1x, F 0.97-1.98x.
- size: 11 to 16 states: **F** (`vectorscan-093`). Gain over A 3.1-3.7x, B 3.0-3.5x, C 3.6-4.2x, D 3.6-4.2x.
  - If the processor has no byte shuffle (SSSE3): **A**. Gain over B 0.94-0.98x, C 1.12-1.18x, D 1.13-1.16x.
- size: hundreds of states or more: **C** (`re2-041`). Gain over A 1.76-2.3x, B 1.74-2.2x, D 0.95-1.01x.
- Anything else: **C** (`re2-041`), the best over all measured cases without special needs.

## Notes

- See the path `sparse-table-of-states` if there are hundreds of states and the table is mostly empty.
- Only the state at the end is wanted here; a report after each step costs more.
