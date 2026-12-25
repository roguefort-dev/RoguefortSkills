# Table for a small checksum

Problem: A checksum needs a fixed table of numbers that can be computed.

Search words: crc, constexpr, lazy initialization, compile time

## Versions

- **A**: the table is made on the heap at the first use; each call gets its address once
- **B**: the table is made at the first use, and each byte asks whether it is there
- **C** `pcsx2-277`: the compiler makes the table; it is part of the program

## Go straight to

- size: checksums of a few bytes: **C** (`pcsx2-277`). Gain over A 1.18-1.21x, B 1.25-1.46x.
- size: checksums of dozens of bytes or more: **A**. Gain over B 1.00-1.06x, C 0.98-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.
