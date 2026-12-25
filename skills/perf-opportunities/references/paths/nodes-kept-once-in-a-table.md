# Nodes kept once in a table

Problem: Keep equal nodes of expression trees only once: look each new node up in a hash table with chains, and add it if it is not there.

Search words: hash function, load factor, hash consing, intern

## Versions

- **A**: a weak hash (shift and exclusive or), and a table of fixed size that is made for the largest job
- **B** `duckdb-008`: a hash with two shifts, an added constant and an exclusive or; table of fixed size
- **C** `curl-001`: the weak hash; the table starts small and grows with the nodes
- **D** `duckdb-008` + `curl-001`: the better hash, and a table that grows
- **E** `seastar-005`: a good hash that is kept in each node and compared first; table of fixed size
- **F** `seastar-005` + `curl-001`: the good hash kept in each node, and a table that grows without computing it again
- **G** `seastar-005` + `duckdb-011`: the good hash kept in each node; the table is made once, in the size of the number of questions. Not if the number of questions is not known before.

## Go straight to

- size: up to about 50,000 questions: **B** (`duckdb-008`). Gain over A 0.98-47x, C 1.55-47x, D 0.71-2.2x, E 1.03-1.24x, F 0.83-2.4x, G 0.70-1.24x. Slower than D in "2000 questions, long chains" (compiled for plain x86-64), F in "2000 questions, long chains" (compiled for plain x86-64), G in "2000 questions, long chains" (compiled with AVX-512).
- size: about a million questions: **G** (`seastar-005` + `duckdb-011`). Gain over A 2.8-27x, B 1.00-2.8x, C 1.41-27x, D 1.08-1.58x, E 1.10-2.8x, F 1.04-1.45x.
  - If the number of questions is not known before: **F** (`seastar-005` + `curl-001`). Gain over A 1.92-25x, B 0.93-2.0x, C 0.97-26x, D 0.93-1.26x, E 1.05-1.96x.
- Anything else: **B** (`duckdb-008`), the best over all measured cases without special needs. Gain over A 0.98-47x.

## Notes

- A table of fixed size must be cleared for each job. Keep its memory from job to job: a new block of 512 KB sometimes came fresh from the system and then cost up to 15 ns more for each of 2,000 questions.
