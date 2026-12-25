# List filled by appending

Problem: Fill a list by appending elements one at a time.

Search words: vector growth, realloc, capacity, dynamic array

## Versions

- **A** `redis-025`: one block; when it is full, all elements move to a block of twice the size. Not if the elements must keep their addresses.
- **B**: one block that grows by 64 places each time. Not if the elements must keep their addresses.
- **C**: one block of the right size from the start. Not if the number of elements is not known before.
- **D** `onetbb-026`: a short table of blocks, each as large as all before it together; no element moves
- **E** `entt-051`: pages of 1,024 elements and a table of pages; no element moves

## Go straight to

- size: about 100 elements: **C**. Gain over A 1.45-3.3x, B 1.15-1.22x, D 1.33-2.7x, E 1.11-2.2x.
  - If the number of elements is not known before: **B**. Gain over A 1.26-2.8x, D 1.16-2.3x, E 0.97-1.81x.
    - If the elements must keep their addresses: **E** (`entt-051`). Gain over D 1.17-1.28x.
- size: 10,000 elements or more; shape: elements of about 8 bytes; use: memory that was used before: **C**. Gain over A 1.34-1.51x, B 2.0-2.2x, D 2.2-2.9x, E 1.90-2.1x.
  - If the number of elements is not known before: **A** (`redis-025`). Gain over B 1.50-1.54x, D 1.49-1.98x, E 1.31-1.51x.
    - If the elements must keep their addresses: **E** (`entt-051`). Gain over D 1.05-1.51x.
- size: 10,000 elements or more; shape: elements of about 64 bytes; use: memory that was used before: **C**. Gain over A 1.85-2.3x, B 3.8-5.3x, D 1.15-2.3x, E 1.28-1.66x.
  - If the number of elements is not known before: **E** (`entt-051`). Gain over A 1.13-1.66x, B 2.3-3.8x, D 0.89-1.41x. Slower than D in "1000000 elements of 64 bytes: filled" (compiled with AVX-512).
- size: about a million elements; use: memory that the system hands out for the first time: **C**. Gain over A 2.3-3.0x, D 1.03-1.87x, E 0.96-1.46x.
  - If the number of elements is not known before: **E** (`entt-051`). Gain over A 1.59-3.1x, D 1.07-1.27x.
- Anything else: **E** (`entt-051`), the best over all measured cases without special needs. Gain over A 0.66-3.1x. Slower than A in "10000 elements of 8 bytes: filled" (compiled with AVX-512).

## Notes

- See the path `list-read-in-pieces` if the time to read the list counts more.
- See the path `room-behind-a-growing-array` if the capacity doubles already, and memory is lost because the allocator rounds sizes up.
- C keeps the addresses only up to the length that was asked for. The constant step of B copies the whole list again and again when it gets long.
- The longest single append of A moves half of all elements; D and E never move one.
