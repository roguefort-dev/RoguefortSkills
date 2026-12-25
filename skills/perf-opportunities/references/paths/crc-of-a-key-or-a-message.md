# Crc of a key or a message

Problem: Make the CRC-32C of a key of a few bytes or of a message.

Search words: crc32c, sse4.2, checksum, castagnoli

## Versions

- **A**: the instruction for one byte, byte by byte. Not if the processor lacks the checksum instruction (SSE4.2).
- **B**: the instruction for 4 bytes, then the one for single bytes. Not if the processor lacks the checksum instruction (SSE4.2).
- **C** `dpdk-056`: the instruction for 8 bytes, then at most one step each of 4, 2 and 1 bytes. Not if the processor lacks the checksum instruction (SSE4.2).
- **D** `redis-116` + `rocksdb-120`: from 192 bytes on three chains over three parts at once, joined with tables; shorter inputs as in C. Not if the processor lacks the checksum instruction (SSE4.2).
- **E** `ffmpeg-111`: no instruction: eight tables, eight bytes in each step

## Go straight to

- size: up to 12 bytes: **B**. Gain over A 2.2-2.6x, C 0.99-1.19x, D 0.94-1.02x, E 1.74-5.5x.
  - If the processor lacks the checksum instruction (SSE4.2): **E** (`ffmpeg-111`).
- size: 16 to 37 bytes: **C** (`dpdk-056`). Gain over A 3.2-6.3x, B 1.02-1.67x, D 0.81-1.07x, E 2.5-13x. Slower than D in "37 bytes" (compiled with AVX-512).
  - If the processor lacks the checksum instruction (SSE4.2): **E** (`ffmpeg-111`).
- size: 64 to 128 bytes: **C** (`dpdk-056`). Gain over A 10-13x, B 1.88-2.1x, D 0.88-1.03x, E 6.2-26x. Slower than D in "64 bytes" (compiled for plain x86-64).
  - If the processor lacks the checksum instruction (SSE4.2): **E** (`ffmpeg-111`).
- size: about 256 to 1,500 bytes: **D** (`redis-116` + `rocksdb-120`). Gain over A 8.3-16x, B 2.0-3.4x, C 0.85-1.65x, E 8.7-23x. Slower than C in "256 bytes" (compiled with AVX-512).
  - If the processor lacks the checksum instruction (SSE4.2): **E** (`ffmpeg-111`).
- size: 4 KB or more: **D** (`redis-116` + `rocksdb-120`). Gain over A 13-20x, B 3.3-4.9x, C 1.66-2.4x, E 11-37x.
  - If the processor lacks the checksum instruction (SSE4.2): **E** (`ffmpeg-111`).
- Anything else: **E** (`ffmpeg-111`), the best over all measured cases without special needs. Gain over A 0.46-1.67x. Slower than A in "64 bytes" (compiled with AVX-512).

## Notes

- See the path `checksum-of-more-bytes` for the CRC-32 with the other polynomial.
- See the path `crc16-of-a-key` for a CRC of 16 bits.
- The tables that join the three parts of D take 16 KB; each length of a part has its own.
- The instruction makes only this one CRC (polynomial of Castagnoli). It cannot make the CRC-32 of zip, PNG or Ethernet.
- D pays because a new step can begin in every cycle, while a single chain waits three cycles for each result.
- The tables of E are in the first cache here; in a program that rarely needs them each use costs misses as well.
