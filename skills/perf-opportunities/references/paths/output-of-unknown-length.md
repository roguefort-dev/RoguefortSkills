# Output of unknown length

Problem: Collect a stream of small pieces whose total length is not known, then read it.

Search words: rope, buffer list, chunked, concatenate

## Versions

- **A**: one buffer; when it is full, a new one of twice the needed size is made and everything is copied
- **B**: the growing array of the library, which may grow in place
- **C** `duckdb-082`: one buffer of the right size from the start. Not if the total size is not known before the first piece.
- **D** `seastar-002`: a list of chunks of 64 KB, each made when it is needed. Not if the reader needs all bytes in one block.
- **E** `seastar-002` + `curl-065`: the same, but empty chunks are kept in a pool for the next output. Not if the reader needs all bytes in one block.
- **F** `brotli-072`: a list of blocks that grow from 4 KB on; at the end all are copied into one buffer
- **G** `brotli-072`: the same without the copy; a list of starts finds a place. Not if the reader needs all bytes in one block.

## Go straight to

- use: time counts; size: a few KB: **C** (`duckdb-082`). Gain over A 2.4-2.8x, B 2.1-2.4x, D 1.35-1.39x, E 0.93-0.98x, F 1.53-1.60x, G 1.42-1.52x.
  - If the total size is not known before the first piece: **E** (`seastar-002` + `curl-065`). Gain over A 2.5-3.0x, B 2.2-2.5x, D 1.37-1.49x, F 1.63-1.64x, G 1.53-1.54x.
    - If the reader needs all bytes in one block: **F** (`brotli-072`). Gain over A 1.53-1.85x, B 1.37-1.53x.
- use: time counts; size: about 200 KB: **C** (`duckdb-082`). Gain over A 4.2-4.9x, B 2.1-3.0x, D 1.86-2.2x, E 0.99-1.24x, F 5.1-6.3x, G 3.9-5.1x.
  - If the total size is not known before the first piece: **E** (`seastar-002` + `curl-065`). Gain over A 3.9-4.5x, B 1.93-2.6x, D 1.78-1.94x, F 4.4-6.2x, G 3.9-4.5x.
    - If the reader needs all bytes in one block: **B**. Gain over A 1.61-2.0x, F 1.68-2.6x.
- use: time counts; size: several MB or more: **E** (`seastar-002` + `curl-065`). Gain over A 3.7-6.3x, B 2.9-3.6x, C 1.55-1.81x, D 2.5-3.6x, F 3.4-5.5x, G 1.68-2.4x.
  - If the reader needs all bytes in one block: **C** (`duckdb-082`). Gain over A 2.2-3.6x, B 1.85-2.0x, F 1.99-3.1x.
    - If the total size is not known before the first piece: **B**. Gain over A 1.07-1.81x, F 1.00-1.56x.
- use: memory asked for counts; size: a few KB (fewest bytes per byte): **C** (`duckdb-082`). Gain over A 2.6x, B 1.98x, D 16x, E 16x, F 2.0x, G 1.00x.
  - If the total size is not known before the first piece: **G** (`brotli-072`). Gain over A 2.6x, B 1.98x, D 16x, E 16x, F 2.0x.
    - If the reader needs all bytes in one block: **B**. Gain over A 1.34x, F 1.01x.
- use: memory asked for counts; size: 200 KB or more (fewest bytes per byte): **C** (`duckdb-082`). Gain over A 2.0-3.0x, B 2.4-3.8x, D 1.00-1.31x, E 1.00-1.31x, F 2.3-2.5x, G 1.25-1.50x.
  - If the total size is not known before the first piece: **D** (`seastar-002`). Gain over A 1.81-3.0x, B 2.4-2.9x, E 1.00x, F 1.73-2.5x, G 0.97-1.50x.
    - If the reader needs all bytes in one block: **F** (`brotli-072`). Gain over A 0.82-1.31x, B 1.04-1.66x. Slower than A in "4194304 bytes, asked from the allocator" (compiled for plain x86-64).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-2.0x.

## Notes

- See the path `output-of-a-claimed-size` if a header states the size, but may be wrong.
- See the path `output-with-a-known-bound` if the output cannot be longer than a multiple of the input.
- The pool of E keeps its largest size until it is cut back.
- B depends on the allocator, and at about 200 KB its times differed much between runs, probably because the array could not always grow in place. In every run it was still well ahead of A and F.
- The memory of E is the room taken from the pool; once the pool is filled, nothing more is asked from the allocator.
