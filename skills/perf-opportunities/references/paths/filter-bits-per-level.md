# Filter bits per level

Problem: A store has several levels, each about ten times as large as the one above; share out the memory for the filters that save reads.

Search words: bloom filter, lsm, monkey, false positive, bits per key

## Versions

- **A**: each filter has 10 bits for each key
- **B** `pebble-083`: the small levels have up to 20 bits for each key, the largest one has 9; the sum is the same
- **C**: each filter has 8 bits for each key
- **D** `pebble-083`: the small levels have up to 16 bits for each key, the largest one has 7; the sum is that of C
- **E** `pebble-085`: 10 bits, but no filter is larger than 1 MB
- **F** `pebble-085`: 10 bits, but no filter is larger than 4 MB
- **G** `pebble-085`: 10 bits, and the largest level has no filter. Not if absent keys are asked for more than now and then.
- **H** `pebble-085` + `pebble-083`: 16 bits, and the largest level has no filter. Not if absent keys are asked for more than now and then.

## Go straight to

- use: keys that are in no level are asked for, and a read costs about a microsecond or more: **B** (`pebble-083`). Gain over A 1.47-1.50x, C 2.6x, D 1.49-1.51x, E 13x, F 3.6x, G 17x, H 16x.
- use: only keys that exist are asked for (fewest reads per key): **B** (`pebble-083`). Gain over A 1.03x, C 1.09x, D 1.01x, E 1.14x, F 1.03x, G 1.03x, H 1.00x. H reads as little as B and needs far less memory: so take H if nearly all keys that are asked for exist.

## Notes

- B and D compare with A and C, which need the same memory.
