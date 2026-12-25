# Random words from a block generator

Problem: Hand out single random numbers of 32 bits from a generator that makes blocks of 64 bytes (a cipher).

Search words: csprng, chacha, refill

## Versions

- **A**: a block is made for each number; the rest becomes the next key or is thrown away
- **B** `redis-161`: one block serves 8 numbers and a new key; whether the process was copied is tested for each number; the numbers stay in the buffer. Not if a copy of the memory must not show numbers that were handed out before.
- **C** `redis-161`: one block serves 8 numbers and a new key; the test for a copied process is made only when a new block is needed, and each number is wiped when it is handed out
- **D** `sqlite-053`: 16 blocks at a time, four side by side; test at a refill, each number wiped
- **E** `sqlite-053`: 16 blocks at a time, but the test for a copied process is made for each number
- **F** `sqlite-053`: 16 blocks at a time, test at a refill, numbers stay in the buffer. Not if a copy of the memory must not show numbers that were handed out before.
- **G** `sqlite-053`: 64 blocks at a time, test at a refill, each number wiped. Takes more memory.
- **H** `ffmpeg-007`: no cipher: the sum of two older outputs in a small ring. Not if nobody may be able to foretell the numbers.

## Go straight to

- use: many numbers, one after the other or between other work: **H** (`ffmpeg-007`). Gain over A 2.4-128x, B 1.24-17x, C 1.19-17x, D 1.04-4.0x, E 1.06-7.2x, F 1.02-4.0x, G 1.04-3.9x.
  - If nobody may be able to foretell the numbers: **D** (`sqlite-053`). Gain over A 2.4-46x, B 1.18-6.0x, C 1.15-5.9x, E 1.02-1.95x, F 0.98-1.00x, G 0.97-1.00x.
- use: a new generator for a single number, the seed is there: **H** (`ffmpeg-007`). Gain over A 1.48-7.6x, B 1.52-8.1x, C 1.51-7.7x, D 10-37x, E 10-37x, F 10-36x, G 41-144x.
  - If nobody may be able to foretell the numbers: **A**. Gain over B 1.02-1.07x, C 1.02x, D 4.9-6.9x, E 4.8-6.9x, F 4.8-6.9x, G 19-28x.
- use: as little memory for each generator as possible (fewest bytes): **A**. Gain over B 3.1x, C 3.1x, D 30x, E 30x, F 30x, G 115x, H 7.3x.
- Anything else: **C** (`redis-161`), the best over all measured cases without special needs. Gain over A 0.98-7.9x.

## Notes

- See the path `few-random-bytes-at-a-time` if a request takes 8 bytes or more.
- See the path `noise-added-to-rows` if the numbers are only noise for samples.
- If the test for a copied process is made only at a refill, a copy hands out the same numbers as its parent until the buffer is empty: throw the buffer away in the child.
- A refill of many blocks makes one number in many slow. If the longest pause counts, take one block.
- The number of the process was read here with a library call that does not enter the kernel (Windows). Where it is a system call, a test for each number costs more.
- Not exactly the same result: within the numbers themselves.
