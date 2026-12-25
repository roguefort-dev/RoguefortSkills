# Place in a buffer beside its address

Problem: A record holds the address of its buffer and the place in it where the data begins, and with both as addresses it is 8 bytes longer than a cache line.

Search words: mbuf, struct size, offset, padding, headroom

## Versions

- **A**: two addresses, 72 bytes
- **B**: two addresses, filled up to two cache lines, 128 bytes. Takes more memory.
- **C** `seastar-040`: one address and the distance to the data in 16 bits, 64 bytes
- **D**: only the address of the data; the buffer is found by clearing its low bits, 64 bytes. Not if the buffers do not begin at multiples of their size, or the place can be at the end of the buffer.

## Go straight to

- size: a few hundred records, all in the near caches: **A**. Gain over B 1.02-1.13x, C 0.95-1.08x, D 0.90-1.01x.
- size: 200,000 records or more; order: one after the other: **A**. Gain over B 1.60-2.3x, C 1.00-1.25x, D 0.96-1.44x.
- size: 200,000 records or more; order: random; use: the records are read: **A**. Gain over B 1.06-1.55x, C 0.97-1.05x, D 0.86-1.08x. Slower than D in "read, 2097152 records, random order" (compiled with AVX-512).
- size: about 200,000 records (20 MB); order: random; use: the records are filled anew: **D**. Gain over A 1.12-1.20x, B 1.46-1.47x, C 1.12-1.18x.
  - If the buffers do not begin at multiples of their size, or the place can be at the end of the buffer: **A**. Gain over B 1.22-1.30x, C 0.98-1.00x.
- size: millions of records; order: random; use: the records are filled anew: **D**. Gain over A 1.26-1.38x, B 1.24-1.49x, C 1.08-1.17x.
  - If the buffers do not begin at multiples of their size, or the place can be at the end of the buffer: **C** (`seastar-040`). Gain over A 1.16-1.17x, B 1.15-1.27x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `short-references-to-objects` if records refer to each other.
- C and D save 8 bytes for each record in every case, also where they gain no time.
- C can hold a distance of up to 65,535 bytes. The buffers themselves were not read in the times.
