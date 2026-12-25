# A part for every other node

Problem: Each of many nodes has a part of its data for every other node; exchange all parts.

Search words: all-to-all, transpose

## Versions

- **A**: each node sends all its messages at once and has a buffer for each one that comes in
- **B** `fftw-039`: in each round every node exchanges with one fixed partner, with one buffer that is used again
- **C** `fftw-038`: in about log2(nodes) rounds the parts are sent in large messages through other nodes, which pass them on

## Go straight to

- size: parts of 8 bytes to 1 KB; use: the time counts: **C** (`fftw-038`). Gain over A 2.1-30x, B 2.0-30x.
- size: parts of 16 KB or more; use: the time counts: **B** (`fftw-039`). Gain over A 1.39-1.98x, C 1.01-3.9x.
- use: the memory for incoming parts counts (fewest KB of receive buffers): **B** (`fftw-039`). Gain over A 7.0-255x, C 4.0-128x.
- Anything else: **C** (`fftw-038`), the best over all measured cases without special needs. Gain over A 0.50-30x. Slower than A in "256 nodes, parts of 1 MB".

## Notes

- Nothing was timed. Assumed: 2,000 ns of work for each message, 0.1 ns for each byte sent, and 0.1 ns more for each byte that arrives beside others. Not counted: the time to copy the parts together in C, and the time a node waits for its partner in B.
- If the cost of a message is waiting and not work, sending all at once is better than pairs for small parts.
