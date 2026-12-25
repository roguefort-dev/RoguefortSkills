# Bytes passed between two ends

Problem: Pass data from a file or connection on to another one without a change.

Search words: splice, sendfile, zero-copy, proxy, relay

## Versions

- **A**: blocks of 32 KB are read, copied into the writer's buffer of 4 KB, and that is written
- **B** `tokio-045`: the same, but a block that is larger than the buffer is written directly
- **C** `haproxy-149`: the data is read straight into the buffer of 4 KB
- **D** `haproxy-149`: the buffer is emptied first, then blocks of 32 KB go past it
- **E** `tokio-045`: the buffer is emptied first, then blocks of 256 KB go past it
- **F**: a direct transfer exists, but a wrapper around the writer hides it, so blocks of 32 KB are copied
- **G** `tantivy-060`: the wrapper is taken off, the system moves the data itself. Not if the system has no direct transfer between these two ends, for example because the source is not a file. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **H** `libuv-088`: the system moves the data itself, 4 MB for each call. Not if the system has no direct transfer between these two ends, for example because the source is not a file. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **I** `ripgrep-056`: the system moves the data itself, up to 1 GB for each call. Not if the system has no direct transfer between these two ends, for example because the source is not a file. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **J** `h2o-041` + `tokio-045`: the system moves the data itself from 16 KB on, less is copied through the buffer. Not if the system has no direct transfer between these two ends, for example because the source is not a file. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **K** `haproxy-149`: a pipe of 64 KB is made; the system moves pages into it and out of it. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **L** `haproxy-149` + `ripgrep-056`: the same with a pipe enlarged to 1 MB. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **M** `haproxy-149` + `h2o-049`: a pipe of 64 KB comes from a pool. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.
- **N** `haproxy-149` + `h2o-049`: a pipe of 1 MB comes from a pool. Not if the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy.

## Go straight to

- size: some hundred bytes: **A**. Gain over B 1.00x, C 1.60x, D 1.60x, E 1.60x, F 1.60x, G 1.42x, H 1.42x, I 1.42x, J 1.00x, K 5.1x, L 20x, M 1.77x, N 1.77x.
- size: about 20 KB: **H** (`libuv-088`). Gain over A 2.7x, B 1.63x, C 3.0x, D 1.63x, E 1.63x, F 1.63x, G 1.00x, I 1.00x, J 1.00x, K 3.0x, L 11x, M 1.21x, N 1.21x.
  - If the system has no direct transfer between these two ends, for example because the source is not a file: **M** (`haproxy-149` + `h2o-049`). Gain over A 2.2x, B 1.35x, C 2.5x, D 1.35x, E 1.35x, F 1.35x, K 2.5x, L 8.8x, N 1.00x.
    - If the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy: **B** (`tokio-045`). Gain over A 1.63x, C 1.86x, D 1.00x, E 1.00x, F 1.00x.
- size: 1 MB or more: **N** (`haproxy-149` + `h2o-049`). Gain over A 7.0-7.2x, B 2.7-2.8x, C 7.3-7.4x, D 2.7-2.8x, E 2.5x, F 2.7-2.8x, G 0.91x, H 0.91x, I 0.91x, J 0.91x, K 1.15-1.24x, L 1.00-1.50x, M 1.14-1.15x.
  - If the program must see or change the bytes, or if the system cannot move pages between the two ends without a copy: **E** (`tokio-045`). Gain over A 2.8-2.9x, B 1.11x, C 2.9-3.0x, D 1.11x, F 1.11x.
- Anything else: **B** (`tokio-045`), the best over all measured cases without special needs. Gain over A 1.00-2.6x.

## Notes

- See the path `send-a-reply-of-many-pieces` if the data lies in memory in several pieces.
- See the path `file-sent-over-a-connection` if the source is a whole file.
- This is a counted model with assumed costs for a call, a copied KB and a moved page: measure them on your system.
- What waits in the writer's buffer must be sent before data goes past it.
- A pipe from a pool must be empty before it goes back; throw it away after an error.
