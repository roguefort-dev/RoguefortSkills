# Batch copied into buffers of fixed size

Problem: Copy each packet of a batch into empty buffers of a fixed size, and cut those that do not fit.

Search words: fragment, scatter, mtu, rx burst

## Versions

- **A**: one loop copies pieces: after each piece it asks whether the packet or the buffer has come to its end
- **B** `duckdb-110`: the buffer sizes of source and target are compared once for a batch; if every packet must fit, a loop copies each one whole, else the loop of A
- **C** `duckdb-110`: the longest packet of the batch is found first; if it fits, a loop copies each one whole, else the loop of A
- **D** `ppsspp-184`: a test for each packet: if it fits, it is copied whole, else the loop of A

## Go straight to

- size: buffers of the target at least as large as those of the source: **B** (`duckdb-110`). Gain over A 1.08-1.60x, C 0.99-1.07x, D 1.02-1.16x.
- size: buffers of the target smaller, but all packets of the batch fit: **C** (`duckdb-110`). Gain over A 1.43-1.48x, B 1.44-1.52x, D 1.07-1.09x.
- size: buffers of the target smaller, and some packets of most batches do not fit: **A**. Gain over B 1.00-1.02x, C 1.00-1.03x, D 0.94-1.04x.
- Anything else: **C** (`duckdb-110`), the best over all measured cases without special needs. Gain over A 0.97-1.60x.

## Notes

- See the path `buffers-for-a-poll-that-finds-little` if the question is how many buffers to take from the pool.
- In B and C the loop for whole packets takes one buffer for each packet from the pool in a single step: test there that so many are left, and take the loop of A if not.
- Batches of 32 packets. The copied bytes are the same in all versions, so the gain shrinks as the packets grow.
