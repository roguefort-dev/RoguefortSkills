# Small messages through a ring

Problem: One thread, or one part of a thread, sends small messages to another one through a ring of slots.

Search words: spsc, ring buffer, false sharing, cached index

## Versions

- **A**: the sender allocates a record for each message, the ring holds its address, and the reader frees it
- **B** `aeron-003`: a record for each slot is made at the start; the ring holds addresses, and the records are filled again and again. Not if the reader keeps a message after it has gone on to the next one. Not if messages have no useful limit for their size: every slot has room for the largest one.
- **C** `aeron-003` + `aeron-047`: the messages lie in the ring itself, and the sender writes them into the slot. Not if the reader keeps a message after it has gone on to the next one. Not if messages have no useful limit for their size: every slot has room for the largest one.
- **D** `aeron-003`: the messages lie in the ring, but the sender makes them beside it and copies them in. Not if the reader keeps a message after it has gone on to the next one. Not if messages have no useful limit for their size: every slot has room for the largest one.
- **E** `aeron-003` + `aeron-047`: the messages are written into the slot, and every slot begins at a multiple of 128 bytes. Not if the reader keeps a message after it has gone on to the next one. Not if messages have no useful limit for their size: every slot has room for the largest one. Takes more memory.

## Go straight to

- threads: one: **C** (`aeron-003` + `aeron-047`). Gain over A 2.2-39x, B 1.10-2.2x, D 1.27-6.4x, E 0.96-3.4x.
  - If the reader keeps a message after it has gone on to the next one: **A**.
- threads: two; size: messages of 16 bytes: **C** (`aeron-003` + `aeron-047`). Gain over A 60-99x, B 0.88-4.4x, D 4.4-16x, E 1.34-4.7x. Slower than B in "16 bytes, 65536 slots, two threads, a message" (compiled for plain x86-64).
  - If the reader keeps a message after it has gone on to the next one: **A**.
- threads: two; size: messages of 64 bytes, 1,024 slots:
  - Compiled for plain x86-64: **B** (`aeron-003`). Gain over A 13x, C 1.26x, D 1.08x, E 1.14x.
    - If the reader keeps a message after it has gone on to the next one: **A**.
  - Compiled with AVX-512 allowed: **E** (`aeron-003` + `aeron-047`). Gain over A 16x, B 1.22x, C 1.18x, D 2.5x.
    - If the reader keeps a message after it has gone on to the next one: **A**.
- threads: two; size: messages of 512 bytes, 1,024 slots: **B** (`aeron-003`). Gain over A 4.0-5.0x, C 1.11-1.16x, D 1.14-1.47x, E 1.06-1.18x.
  - If the reader keeps a message after it has gone on to the next one: **A**.
- threads: two; size: messages of 512 bytes, 65,536 slots: **C** (`aeron-003` + `aeron-047`). Gain over A 4.2-4.3x, B 1.13-1.33x, D 1.14-1.31x, E 0.93-1.05x.
  - If the reader keeps a message after it has gone on to the next one: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `one-ring-for-several-senders` if several threads send.
- See the path `queue-between-two-threads` if the messages are one word and the question is how the two sides tell their positions.
- See the path `short-messages-between-two-processes` if the alternative is a pipe, or the sides are two processes.
- See the path `stages-behind-a-queue` if it is open whether the second stage gets a thread of its own.
- See the path `ring-beside-words-of-another-thread` if words beside the ring are written by another thread.
- See the path `payloads-of-many-sizes-through-a-queue` if the messages already lie in buffers and have many sizes.
- These rings have one sender and one reader. Each looks at the position of the other only when the ring seems full or empty. In all versions with messages in the ring its first slot begins at a multiple of 128 bytes.
- Bytes for each slot with messages of 16 bytes: 16 in C and D, 128 in E, 40 in B. With 512 bytes C and E are the same code and layout.
- With two threads and 65,536 slots the times of B and E for 16 and 64 bytes changed from run to run. For 64 bytes only one thing was the same in every run: E was the fastest with AVX-512 allowed.
- Records of B that lay spread over the heap instead of side by side were faster with two threads and 1,024 slots in every run, and slower with one thread and 65,536 slots.
