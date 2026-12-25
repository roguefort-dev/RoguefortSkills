# Addresses in order

Problem: Sort a list of 64-bit addresses that are all multiples of 8.

Search words: pointers, radix sort, quicksort

## Versions

- **A**: the sort of the library on the 64-bit numbers
- **B**: smallest address subtracted, three low zero bits dropped; if the rest fits 32 bits, the library sorts 32-bit numbers. Takes more memory.
- **C** `questdb-005`: one split by the top byte that differs, into a second buffer; the library sorts each part. Takes more memory.
- **D** `tigerbeetle-005`: radix sort by bytes from the lowest up; a byte that is alike in all keys is left out. Takes more memory.
- **E** `meshopt-015`: smallest address subtracted, low bits dropped, then a radix sort of the 32-bit numbers; if they do not fit, a radix sort of the 64-bit ones. Takes more memory.
- **F**: quicksort that splits with the compress instruction on lanes of 64 bits, a sorting network for short parts. Needs AVX-512. Takes more memory.
- **G** `duckdb-069`: smallest address subtracted, low bits dropped, the same quicksort on lanes of 32 bits; if they do not fit, on 64 bits. Needs AVX-512. Takes more memory.

## Go straight to

- size: about a hundred addresses: **G** (`duckdb-069`). Gain over A 0.94-1.31x, B 1.01-1.42x, C 1.00-1.36x, D 2.4-3.4x, E 1.90-3.0x, F 0.84-1.30x. Slower than F in "100 addresses, 47 bits" (compiled for plain x86-64).
  - On a processor without AVX-512: **A**. Gain over B 1.08-1.12x, C 1.05-1.06x, D 2.0-2.6x, E 1.58-2.7x.
- size: thousands or more; shape: largest minus smallest is below 32 GB: **E** (`meshopt-015`). Gain over A 1.85-2.6x, B 1.96-2.7x, C 1.35-2.4x, D 1.27-1.49x, F 1.29-1.99x, G 1.03-1.56x.
  - If memory is tight: **A**.
- size: thousands or more; shape: anywhere in the address space: **D** (`tigerbeetle-005`). Gain over A 1.27-1.53x, B 1.27-1.57x, C 1.11-1.49x, E 0.99-1.14x, F 0.94-1.14x, G 0.95-1.15x.
  - If memory is tight: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Dropping three bits is right only if they are the same in all keys: test it with an OR over the differences if it is not sure.
- The memory is a second buffer as long as the list, needed only while it sorts.
- Only the numbers are sorted: records that go with them need a stable sort (D, E) or their place in the key.
