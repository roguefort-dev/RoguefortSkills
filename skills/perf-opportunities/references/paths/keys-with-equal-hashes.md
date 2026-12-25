# Keys with equal hashes

Problem: A hash table whose keys may come from a stranger who chooses many keys with the same hash.

Search words: hash flooding, siphash, denial of service, balanced tree

## Versions

- **A**: open slots searched one after the other, with a cheap hash that everybody knows
- **B**: bins with a cheap hash, each bin a sorted list
- **C**: bins with a cheap hash; a bin with more than 8 keys becomes a tree
- **D** `envoy-015`: a keyed hash made for this (SipHash) with a secret seed
- **E** `envoy-015`: a fast hash of a few multiplications with a secret seed. Not if the hash must be proven safe against chosen keys.
- **F** `luajit-002`: a cheap hash; a key whose search gets longer than 24 slots goes to a second table with a keyed hash
- **G** `luajit-002`: a cheap hash; if an insert passes more than 100 keys, the whole table is built again with a keyed hash

## Go straight to

- shape: nobody chooses the keys: **A**. Gain over B 2.2-3.0x, C 2.1-2.9x, D 2.1-2.7x, E 1.06-1.20x, F 0.92-1.02x, G 0.90-1.01x.
- shape: a stranger can choose keys with one hash: **E** (`envoy-015`). Gain over A 0.98-916x, B 2.0-72x, C 1.98-6.0x, D 1.82-2.2x, F 1.00-4.6x, G 0.96-7.7x.
  - If the hash must be proven safe against chosen keys: **D** (`envoy-015`). Gain over A 0.44-454x, B 1.05-35x, C 1.02-3.0x, F 0.45-2.3x, G 0.43-3.5x. Slower than A in "100 keys, 5% with one hash" (compiled with AVX-512), F in "100 keys, 5% with one hash" (compiled with AVX-512), G in "100 keys, 5% with one hash" (compiled with AVX-512).
- Anything else: **F** (`luajit-002`), the best over all measured cases without special needs. Gain over A 0.98-200x.

## Notes

- See the path `keys-that-an-attacker-chose` if the keys are whole numbers of 32 bits.
- B and C need keys that can be ordered, but no secret. For D to G the seed must stay secret and be new for each process.
- In F an insert must look for the key in the open slots too, before it goes to the second table. Else a key that came in before its place was crowded is stored twice. F is faster than D while few keys share a hash, and slower if most of them do.
