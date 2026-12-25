# Value of the longest matching prefix

Problem: Rules give a value to a prefix of 1 to 32 bits of an address; find the value of the longest prefix that fits.

Search words: routing, lpm, ipv4, trie, longest prefix match

## Versions

- **A**: a hash table for each length, asked from the longest length down
- **B**: halving over the lengths: hash tables that also hold marks for longer prefixes
- **C** `nginx-009`: a tree with one bit of the address for each step
- **D** `nginx-009`: the first 16 bits are an index; behind it a short sorted list of ranges, searched by halving
- **E**: a table by the first 16 bits, then blocks of 256 for the next 8 bits and for the last 8. Takes more memory.
- **F** `haproxy-140`: the same three steps; the first entries of 8 addresses are loaded before any is used. Takes more memory. Not if addresses come one at a time.
- **G** `rocksdb-133`: the same three steps; the first entries of 8 addresses are prefetched. Takes more memory. Not if addresses come one at a time.
- **H** `dpdk-040`: a table by the first 24 bits with entries of 4 bytes; an entry holds the value or names a block of 256 for the last 8 bits. Takes more memory.
- **I** `dpdk-040` + `seastar-040`: the same table with entries of 2 bytes. Takes more memory. Not if the value and its flag do not fit into 16 bits, or more than 32,768 blocks for long prefixes are needed.
- **J** `haproxy-140` + `dpdk-040` + `seastar-040`: entries of 2 bytes; those of 8 addresses are loaded before any is used. Takes more memory. Not if the value and its flag do not fit into 16 bits, or more than 32,768 blocks for long prefixes are needed. Not if addresses come one at a time.
- **K** `rocksdb-133` + `dpdk-040` + `seastar-040`: entries of 2 bytes; those of 8 addresses are prefetched. Takes more memory. Not if the value and its flag do not fit into 16 bits, or more than 32,768 blocks for long prefixes are needed. Not if addresses come one at a time.

## Go straight to

- size: about 100 rules: **I** (`dpdk-040` + `seastar-040`). Gain over A 39-43x, B 38-44x, C 43-56x, D 5.1-5.3x, E 3.0-3.1x, F 2.4-2.5x, G 2.6-2.7x, H 1.00-1.34x, J 0.94-0.96x, K 0.96-1.02x.
  - If memory is tight: **D** (`nginx-009`). Gain over A 7.4-8.4x, B 7.4-8.3x, C 8.4-11x.
- size: about 10,000 rules: **I** (`dpdk-040` + `seastar-040`). Gain over A 77-83x, B 45-53x, C 41-55x, D 5.5-8.6x, E 2.5-3.3x, F 2.2-2.7x, G 2.2-3.0x, H 1.07-1.92x, J 0.91-0.96x, K 0.97-0.98x.
  - If memory is tight: **D** (`nginx-009`). Gain over A 9.1-15x, B 6.1-8.4x, C 6.5-7.6x.
- size: about 500,000 rules: **I** (`dpdk-040` + `seastar-040`). Gain over A 44-69x, B 47-58x, C 44-63x, D 8.9-22x, E 1.79-2.0x, F 1.50-1.88x, G 1.58-1.83x, H 1.10-1.41x, J 0.90-0.98x, K 0.90-0.99x. Slower than J in "500,000 rules, 2,000 addresses with skew" (compiled for plain x86-64), K in "500,000 rules, addresses anywhere" (compiled with AVX-512).
  - If memory is tight: **D** (`nginx-009`). Gain over A 3.1-5.0x, B 2.6-5.7x, C 2.8-5.0x.
- Anything else: **D** (`nginx-009`), the best over all measured cases without special needs. Gain over A 3.1-15x.

## Notes

- See the path `rule-changed-in-a-table-of-prefixes` if the question is how to change such a table.
- See the path `code-under-any-of-several-prefixes` if it is enough to know whether any prefix fits.
- See the path `prefixes-of-a-key` if the prefixes are texts and all that fit are wanted.
- The table by 24 bits takes 32 MB with entries of 2 bytes and 64 MB with 4, for any number of rules. The form with three steps takes about 0.3 MB for 100 rules, but about 66 MB for 500,000 in all parts of the address space. D takes a quarter of a megabyte at least.
- If an entry of 2 bytes is too small and memory is not tight, take H, the same table with entries of 4 bytes.
- As timed, a value of 0 means that no prefix fits, and the forms that take 8 addresses need a loop for the rest of a list.
- Most rules had 16 to 24 bits, as in the internet. If many are longer than 24 bits, more blocks and second reads are needed.
- The time to build or change the tables was not measured here. Addresses of 128 bits need more steps.
