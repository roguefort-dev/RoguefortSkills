# Records over cache lines

Problem: Read a few fields of records in an array, in random order.

Search words: struct layout, field order, cache line, alignment

## Versions

- **A**: the records have 72 bytes, so most of them lie on two cache lines
- **B**: the records have 64 bytes, but the array starts in the middle of a cache line
- **C** `tigerbeetle-037` + `aeron-043`: the records have 64 bytes, and the array starts on a cache line. Needs a storage order of its own.
- **D**: each record is filled up to 128 bytes. Needs a storage order of its own. Takes more memory.

## Go straight to

- size: a few hundred records, which fit into the first cache: **A**. Gain over B 1.00-1.01x, C 1.00x, D 1.00-1.01x.
- size: thousands of records, which fit into the second cache:
  - Compiled for plain x86-64: **C** (`tigerbeetle-037` + `aeron-043`). Gain over A 1.19x, B 1.25x, D 1.01x.
    - If the storage order is given: **A**. Gain over B 1.05x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.05x, C 0.98x, D 1.01x.
- size: a million records: **C** (`tigerbeetle-037` + `aeron-043`). Gain over A 1.42-1.45x, B 1.61-1.63x, D 1.05-1.06x.
  - If the storage order is given: **A**. Gain over B 1.11-1.15x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The first, the middle and the last word of the 64 used bytes were read. If a reader needs only one word, less is gained.
- To come from 72 to 64 bytes, a field has to be left out or made smaller.
- `haproxy-057` says how to align such records without making the type larger.
