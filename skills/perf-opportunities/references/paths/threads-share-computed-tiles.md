# Threads share computed tiles

Problem: Several threads ask for tiles of a picture that take long to compute; each tile that is asked for has to be there once it is needed.

Search words: single flight, contention

## Versions

- **A**: a missing tile is computed while the lock of the store is held
- **B** `nats-071`: each thread has a store of its own and computes every tile that it needs. Takes more memory.
- **C** `varnish-144`: a missing tile is marked as "in work" and computed without the lock; who needs it meanwhile waits for it
- **D** `varnish-144` + `libvips-071`: the same, but a thread looks at all of its tiles under one lock, first takes those that are ready or free, and waits for those in work of others only at the end

## Go straight to

- threads: 1: **A**. Gain over B 0.99x, C 1.00-1.01x, D 0.99-1.00x.
- threads: 4; size: a tile takes about 2 us: **D** (`varnish-144` + `libvips-071`). Gain over A 2.2-4.8x, B 0.96-1.53x, C 1.16-1.82x.
- threads: 8; size: a tile takes about 2 us: **B** (`nats-071`). Gain over A 1.75-11x, C 2.0-8.9x, D 1.35-3.8x.
  - If memory is tight: **D** (`varnish-144` + `libvips-071`). Gain over A 1.25-3.1x, C 1.43-2.4x.
- threads: 4 or 8; size: a tile takes about 50 us; hits: the threads want the same tiles: **D** (`varnish-144` + `libvips-071`). Gain over A 2.1-2.7x, B 2.0-2.5x, C 2.1-2.6x.
- threads: 4 or 8; size: a tile takes about 50 us; hits: each thread wants tiles of its own: **C** (`varnish-144`). Gain over A 4.0-8.1x, B 0.99-1.00x, D 1.00x.
- Anything else: **D** (`varnish-144` + `libvips-071`), the best over all measured cases without special needs. Gain over A 1.00-8.1x.

## Notes

- See the path `slow-work-for-one-key-at-a-time` if each thread asks for one key at a time.
- Measured with tiles that take 2 us and 50 us, with threads that want the same tiles and with threads that want tiles of their own.
- D needs to know all tiles of a request beforehand, and must be able to use them in any order. Each request asked for 4 tiles here.
- If the work of a thread fails in C or D, it must mark the tile as missing again and wake the others, or they wait for ever.
- B computes a tile again for each thread that wants it. The memory of all stores was there before the clock started.
