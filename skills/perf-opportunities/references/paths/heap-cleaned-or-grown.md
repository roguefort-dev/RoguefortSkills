# Heap cleaned or grown

Problem: Decide in a heap with a copying collector whether to clean or to grow when it is full.

Search words: garbage collector, heap size, occupancy, semispace

## Versions

- **A**: the heap grows up to its limit before anything is cleaned. Takes more memory.
- **B**: always clean; if that frees nothing, 1 MB more
- **C** `redis-025`: always clean; if less than a tenth became free, twice the size
- **D** `wasmtime-024`: clean only if the heap is larger than twice of what lived after the last cleaning, else grow to twice the size
- **E** `wasmtime-024` + `curl-070`: the same, and the heap starts with the size that earlier runs needed. Not if nothing is known about the size that earlier runs needed.
- **F** `capnp-011`: always clean; then the heap gets twice the size of what lives, smaller too

## Go straight to

- use: a long run that makes much garbage:
  - Compiled for plain x86-64: **A**. Gain over B 1.20-1.41x, C 1.15-1.58x, D 1.01-1.23x, E 1.03-1.33x, F 1.17-1.33x.
    - If memory is tight: **D** (`wasmtime-024`). Gain over B 0.98-1.38x, C 1.13-1.29x, E 1.01-1.09x, F 1.08-1.16x.
  - Compiled with AVX-512 allowed: **D** (`wasmtime-024`). Gain over A 0.87-1.06x, B 0.95-1.40x, C 1.05-1.25x, E 0.99-1.04x, F 1.04-1.12x. Slower than A in "much garbage, 300 KB live, per MB allocated" (compiled with AVX-512).
- use: everything that is made stays alive: **A**. Gain over B 16-17x, C 2.1-2.3x, D 1.93-2.1x, E 1.00-1.01x, F 2.1-2.3x.
  - If memory is tight: **E** (`wasmtime-024` + `curl-070`). Gain over B 16-17x, C 2.1-2.3x, D 1.93-2.1x, F 2.1-2.3x.
    - If nothing is known about the size that earlier runs needed: **D** (`wasmtime-024`). Gain over B 8.2-8.4x, C 1.10-1.11x, F 1.10x.
- use: a short run: **A**. Gain over B 1.25-2.0x, C 1.26-1.68x, D 1.20-1.33x, E 0.99-1.04x, F 1.22-1.67x.
  - If memory is tight: **E** (`wasmtime-024` + `curl-070`). Gain over B 1.20-2.0x, C 1.27-1.68x, D 1.22-1.31x, F 1.23-1.67x.
    - If nothing is known about the size that earlier runs needed: **D** (`wasmtime-024`). Gain over B 0.94-1.58x, C 1.05-1.30x, F 1.01-1.29x.
- use: the size of the heap counts (fewest MB): **C** (`redis-025`). Gain over A 1.00-341x, B 0.50-5.6x, D 1.00-2.0x, E 0.64-53x, F 1.00-1.56x. Slower than B in "short run: 6 MB of start-up data, then 4 MB of garbage: largest heap" (compiled for plain x86-64), E in "everything lives, 60 MB: largest heap" (compiled for plain x86-64).
- Anything else: **D** (`wasmtime-024`), the best over all measured cases without special needs. Gain over A 0.48-1.06x. Slower than A in "everything lives, 60 MB, per MB allocated" (compiled with AVX-512).

## Notes

- Measured with a heap whose memory is asked for at once and touched only when it is used, so growing costs no copy.
- All versions need a second area for the copy of what lives.
- When the heap has reached its limit, D and E must clean in any case. The plain rule would only try to grow, for ever.
