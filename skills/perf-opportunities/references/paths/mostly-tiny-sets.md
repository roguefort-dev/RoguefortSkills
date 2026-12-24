# Mostly tiny sets

Problem: Each of many objects owns a set of small numbers; most sets have no or one member.

## Versions

- **A**: a hash table for each set
- **B**: an ordered tree of the library for each set
- **C**: a sorted array for each set
- **D** `duckdb-064` + `netty-036`: one word for each set: its lowest bits tell whether the rest is one member or the address of a larger form (a sorted array, above 127 members a hash table). Not if a member does not fit beside the bits of the mark, such as any 64-bit number.
- **E** `abseil-095`: 16 bytes for each set, which hold either 3 members or the address of the same larger forms

## Go straight to

- size: no or one member; use: the time counts: **D** (`duckdb-064` + `netty-036`). Gain over A 1.89-24x, B 1.45-13x, C 0.69-13x, E 1.15-1.67x. Slower than C in "0 or 1 members, is it a member" (compiled for plain x86-64).
  - If a member does not fit beside the bits of the mark, such as any 64-bit number: **E** (`abseil-095`). Gain over A 1.33-14x, B 1.26-7.9x, C 0.58-7.9x. Slower than C in "0 or 1 members, is it a member" (compiled with AVX-512).
- size: 2 to 10 members; use: members are added: **E** (`abseil-095`). Gain over A 1.48-1.68x, B 1.16-1.20x, C 1.02-1.24x, D 1.48-1.57x.
- size: 2 to 10 members; use: asked or listed much more often than changed: **C**. Gain over A 1.32-5.5x, B 1.55-2.8x, D 1.35-2.5x, E 1.34-2.0x.
- size: mostly tiny, a few with thousands; use: members are added and asked for:
  - Compiled for plain x86-64: **E** (`abseil-095`). Gain over A 0.93-1.30x, B 2.1-2.9x, C 1.29-2.2x, D 0.99-1.06x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 2.1-3.5x, C 1.56-2.2x, D 1.04-1.18x, E 1.00-1.22x.
- size: mostly tiny, a few with thousands; use: listed in order: **C**. Gain over A 18x, B 5.8-5.9x, D 17-18x, E 17-18x.
- size: no or one member; use: the memory counts (fewest bytes): **D** (`duckdb-064` + `netty-036`). Gain over A 8.0x, B 8.0x, C 5.0x, E 2.0x.
  - If a member does not fit beside the bits of the mark, such as any 64-bit number: **E** (`abseil-095`). Gain over A 4.0x, B 4.0x, C 2.5x.
- size: 2 to 10 members; use: the memory counts (fewest bytes): **C**. Gain over A 1.94x, B 1.41x, D 1.43x, E 1.32x.
- size: mostly tiny, a few with thousands; use: the memory counts (fewest bytes): **D** (`duckdb-064` + `netty-036`). Gain over A 1.87x, B 2.4x, C 1.21x, E 1.10x.
  - If a member does not fit beside the bits of the mark, such as any 64-bit number: **E** (`abseil-095`). Gain over A 1.70x, B 2.2x, C 1.10x.
- Anything else: **C**, the best over all measured cases without special needs.

## Notes

- See the path `short-text-in-each-object` if the members are the characters of a text.
- See the path `few-items-in-each-object` if each object holds a list, where order and repeats count.
- See the path `none-one-or-several-members` if the set is one word of 64 bits and you only ask whether it has none, one or several members.
- See the path `events-with-a-few-values-copied-into-a-queue` if the objects are events that are copied into a queue and freed again.
- Three members fit into 16 bytes only if a member has 32 bits.
