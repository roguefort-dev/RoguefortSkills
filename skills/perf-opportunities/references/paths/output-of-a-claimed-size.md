# Output of a claimed size

Problem: Unpack data whose header states the size of the output, and give the output to a receiver that keeps it.

Search words: decompress, preallocate, size hint, untrusted

## Versions

- **A**: one cleared buffer of the claimed size, made before the first byte is read; the receiver copies it
- **B**: one buffer of the claimed size that is not cleared; the receiver copies it
- **C** `envoy-053`: the same buffer, which the receiver takes over. Not if the receiver must have the bytes in memory of its own.
- **D** `re2-072`: a small buffer that doubles as the output grows, up to the claimed size; the receiver copies it
- **E** `re2-072` + `envoy-053`: the same, which the receiver takes over. Not if the receiver must have the bytes in memory of its own.
- **F** `snappy-069`: blocks of 64 KB that are made when they are reached; the receiver copies them
- **G** `snappy-069` + `envoy-053`: the same, and the receiver takes over the list of blocks. Not if the receiver must have the bytes in memory of its own.

## Go straight to

- use: time counts; shape: the header is right; size: up to about 100 KB: **C** (`envoy-053`). Gain over A 1.17-1.20x, B 1.10-1.14x, D 1.16-1.31x, E 1.05-1.18x, F 1.26-1.35x, G 1.14-1.21x.
  - If the receiver must have the bytes in memory of its own: **A**. Gain over B 0.92-0.96x, D 0.97-1.10x, F 1.06-1.13x.
- use: time counts; shape: the header is right; size: 1 MB or more: **G** (`snappy-069` + `envoy-053`). Gain over A 1.36-1.53x, B 1.35-1.47x, C 1.20-1.32x, D 1.55-2.3x, E 1.43-2.0x, F 1.09-1.24x.
  - If the receiver must have the bytes in memory of its own: **F** (`snappy-069`). Gain over A 1.23-1.26x, B 1.18-1.25x, D 1.42-1.87x.
- use: time counts; shape: the header can claim far more than there is: **E** (`re2-072` + `envoy-053`). Gain over A 4.4x, B 4.3-4.4x, C 4.4x, D 1.22-1.23x, F 1.22-1.25x, G 1.06-1.07x.
  - If the receiver must have the bytes in memory of its own: **D** (`re2-072`). Gain over A 3.6x, B 3.5-3.6x, F 1.00-1.01x.
- use: memory asked for counts; shape: the header is right (fewest bytes): **C** (`envoy-053`). Gain over A 1.98-2.0x, B 1.98-2.0x, D 1.98-3.6x, E 1.00-2.6x, F 2.0x, G 1.00-1.02x.
  - If the receiver must have the bytes in memory of its own: **A**. Gain over B 1.00x, D 1.00-1.79x, F 1.00-1.01x.
- use: memory asked for counts; shape: the header can claim far more than there is (fewest bytes): **F** (`snappy-069`). Gain over A 1021x, B 1021x, C 1021x, D 1.93x, E 1.93x, G 1.00x.
- Anything else: **F** (`snappy-069`), the best over all measured cases without special needs. Gain over A 0.89-3.6x. Slower than A in "100 KB, ns per KB produced" (compiled for plain x86-64).

## Notes

- See the path `output-of-unknown-length` if no size is stated at all.
- See the path `output-whose-size-can-be-guessed` if the size is not stated, or only as a hint, and nobody takes the buffer over.
- In blocks, a copy from an earlier place can cross from one block to the next, and must be cut there.
- Freed blocks below 1 MB were used again in this measurement, as good allocators do; larger ones came from the system each time.
- Data that end before the claimed size are refused by all versions, so the last cases measure the way to a refusal.
