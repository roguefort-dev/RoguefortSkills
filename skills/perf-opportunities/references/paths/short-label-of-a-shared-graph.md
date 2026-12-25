# Short label of a shared graph

Problem: Give each node of a graph of expressions a name: its text with all parts written out, cut after a fixed number of bytes.

Search words: fingerprint, dag, exponential

## Versions

- **A**: each part returns its whole text as a new string, the caller joins them; the result is cut at the end
- **B**: all parts append to one text, which is cut at the end
- **C** `faiss-088`: all parts append to one text, and each append and each step down first tests whether the limit is reached
- **D** `capnp-001`: each visited part counts down a budget as large as the limit; the walk ends at zero, then the text is cut
- **E** `postgresql-111`: each node keeps its text, already cut to the limit; larger texts are made from these, parts before their users. Not if only a few nodes of a large graph need a name.

## Go straight to

- shape: a tree of about 15 nodes: **B**. Gain over A 7.8-8.2x, C 1.42-2.2x, D 1.01-1.02x, E 1.03-1.33x.
- shape: a tree of about 1,000 nodes:
  - Compiled for plain x86-64: **D** (`capnp-001`). Gain over A 8.9-12x, B 1.00-1.45x, C 1.34-2.1x, E 0.89-0.97x. Slower than E in "tree of 1,000, 20 characters" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **E** (`postgresql-111`). Gain over A 9.4-14x, B 1.09-1.53x, C 1.48-2.3x, D 1.06-1.13x.
    - If only a few nodes of a large graph need a name: **D** (`capnp-001`). Gain over A 8.8-12x, B 1.02-1.35x, C 1.31-2.2x.
- shape: parts are shared, level after level: **E** (`postgresql-111`). Gain over A 224-21603x, B 11-1031x, C 1.61-52x, D 1.49-96x.
  - If only a few nodes of a large graph need a name: **C** (`faiss-088`). Gain over A 9.7-10915x, B 0.52-505x, D 0.51-1.84x. Slower than B in "10 levels, each used twice, 10000 characters" (compiled for plain x86-64), D in "10 levels, each used twice, 10000 characters" (compiled for plain x86-64).
- Anything else: **D** (`capnp-001`), the best over all measured cases without special needs. Gain over A 7.6-12178x.

## Notes

- D is right only if each part writes at least one byte: with empty names it can stop before the limit is reached.
- In a graph with a circle, A and B never end, and E finds no order for the nodes; C and D stop at the limit if each part writes something.
- The cut counts bytes: with other letters than ASCII it can fall inside a character, in all versions.
