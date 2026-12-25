# Many active states

Problem: Run a machine that can be in many states at once over a text.

Search words: nfa, bit-parallel, sparse set, thompson

## Versions

- **A**: a flag for each state; all successors of each active state are visited through a list
- **B**: the active states are the bits of a word, visited one after the other
- **C** `vectorscan-015`: all states move at once: a shift and a mask for each distance; a loop only for the special states
- **D** `vectorscan-015` + `duckdb-035`: the same without the test for no active state, because one is always active
- **E** `vectorscan-015` + `haproxy-080`: the shifts with the test for no active state; the last set of special states is kept with its result
- **F** `re2-033`: each set of states becomes one state of a table that is filled when a step is taken for the first time. Takes more memory.

## Go straight to

- shape: text or random bytes: **C** (`vectorscan-015`). Gain over A 15-35x, B 1.27-4.5x, D 0.94-1.04x, E 0.94-1.22x, F 2.1-7.7x.
- shape: long runs of the same byte: **E** (`vectorscan-015` + `haproxy-080`). Gain over A 14-37x, B 2.1-12x, C 0.93-4.6x, D 0.92-4.7x, F 0.69-1.07x. Slower than F in "20 special states, many active, runs" (compiled for plain x86-64).
- Anything else: **E** (`vectorscan-015` + `haproxy-080`), the best over all measured cases without special needs. Gain over A 14-37x.

## Notes

- See the path `squares-attacked-by-a-set-of-pieces` if the bits are squares of a board.
- The table made on the way must be emptied when it grows too large. With some machines it is soon complete, and each byte costs one load. With others new sets keep coming, the table is thrown away again and again, and it falls far behind the shifts.
- B to E hold the states in one word of 64 bits. More states need several words, and the shifts must carry bits from one word to the next.
