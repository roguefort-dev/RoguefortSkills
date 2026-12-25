# Keys that an attacker chose

Problem: Find the slot for a 32-bit key in a hash table whose keys come from outside.

Search words: hash function, seed, hash flooding, multiply-shift, siphash

## Versions

- **A**: times 31, then the low bits. Not if somebody can choose the keys to do harm.
- **B** `haproxy-007`: the remainder of a prime number. Not if somebody can choose the keys to do harm.
- **C**: two rounds of shift and product mix all bits, without a seed. Not if somebody can choose the keys to do harm.
- **D**: the same rounds after an exclusive or with the seed of the table
- **E** `haproxy-007`: the same, and the table is built again with a new seed when a key needs more than 64 steps
- **F** `haproxy-007`: one product with an odd number, then the high bits. Not if somebody can choose the keys to do harm.
- **G** `envoy-015`: the short form of xxHash with the seed of the table
- **H** `abseil-047`: seed and key joined, one wide product, both halves joined

## Go straight to

- hits: keys that nobody chose to do harm: **F** (`haproxy-007`). Gain over A 1.02-628x, B 1.11-3.1x, C 1.28-6.8x, D 1.34-6.9x, E 1.34-6.9x, G 1.57-8.1x, H 1.17-6.9x.
  - If somebody can choose the keys to do harm: **H** (`abseil-047`). Gain over D 0.89-1.97x, E 0.88-1.96x, G 1.04-2.3x. Slower than D in "keys random, ns per lookup" (compiled for plain x86-64), E in "keys random, ns per lookup" (compiled for plain x86-64).
- hits: keys chosen to fall into the same slots:
  - Compiled for plain x86-64: **E** (`haproxy-007`). Gain over A 0.74-91x, B 0.83-91x, C 0.97-92x, D 1.00-1.01x, F 0.74-92x, G 1.15-1.19x, H 1.11-1.13x. Slower than A in "keys chosen against the prime, ns per lookup" (compiled for plain x86-64), B in "keys chosen against times 31, ns per lookup" (compiled for plain x86-64), F in "keys chosen against times 31, ns per lookup" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **H** (`abseil-047`). Gain over A 0.87-106x, B 0.96-105x, C 1.11-107x, D 1.13-1.15x, E 1.13-1.15x, F 0.84-106x, G 1.33-1.35x. Slower than A in "keys chosen against the prime, ns per lookup" (compiled with AVX-512), F in "keys chosen against the prime, ns per lookup" (compiled with AVX-512).
- hits: keys that nobody chose to do harm; use: the time to build counts: **F** (`haproxy-007`). Gain over A 0.98-716x, B 1.10-2.0x, C 1.24-6.3x, D 1.32-6.2x, E 1.32-6.4x, G 1.49-7.1x, H 1.11-4.4x.
  - If somebody can choose the keys to do harm: **H** (`abseil-047`). Gain over D 1.19-2.5x, E 1.16-2.5x, G 1.33-2.8x.
- hits: keys chosen to fall into the same slots; use: the time to build counts: **H** (`abseil-047`). Gain over A 0.88-138x, B 0.97-134x, C 1.11-138x, D 1.18-1.20x, E 1.17-1.24x, F 0.89-136x, G 1.31-1.36x. Slower than A in "keys chosen against the prime, table built, ns per key" (compiled with AVX-512), F in "keys chosen against the prime, table built, ns per key" (compiled for plain x86-64).
- Anything else: **H** (`abseil-047`), the best over all measured cases without special needs. Gain over A 0.16-284x. Slower than A in "keys in a row, ns per lookup" (compiled for plain x86-64).

## Notes

- See the path `index-from-keys-in-regular-steps` if the keys are harmless but lie in regular steps.
- See the path `keys-with-equal-hashes` if the keys are texts or longer than one machine word, or a second table or a tree for crowded places is possible.
- With D, E, G and H the order of the slots differs from table to table. Do not write it to a file or rely on it.
- The seed must be random and must stay secret. None of these hashes is made against somebody who can measure the time of many lookups; take a keyed hash such as SipHash there.
- E needs a limit for the number of rebuilds, or a larger table after a few. In a nearly full table no seed keeps every key within 64 steps, and the building never ends.
- Each set of chosen keys was made against one of A, B, C and F. The other three can be fast on it by luck, but an attacker knows which function the program uses.
- On keys chosen against one of A, B, C or F that function looks at about 1,000 slots for each key. The versions with a seed look at about as many as on random keys, all four alike.
