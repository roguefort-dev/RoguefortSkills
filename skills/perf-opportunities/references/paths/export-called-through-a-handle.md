# Export called through a handle

Problem: Call an exported function, again and again, through a handle that a host program keeps for it.

Search words: wrapper, invalidation, persistent handle

## Versions

- **A**: the handle holds the numbers of the instance, the type and the export; each call looks up all three
- **B** `haproxy-081`: the handle holds the address of the code and the layout of the type; a call tests only that the handle belongs to this store. Not if the exports of an instance can change after the handle was made.
- **C** `mgba-084`: the same, and the version of the instance; if the instance has another version now, the handle is looked up again
- **D** `curl-015`: one table with the code and layout of all functions of the store; the handle holds one number

## Go straight to

- size: a few handles, all in the caches: **C** (`mgba-084`). Gain over A 1.40-1.55x, B 1.00-1.01x, D 1.12-1.13x.
- size: hundreds of thousands of handles, called in any order: **C** (`mgba-084`). Gain over A 1.60-1.65x, B 0.99-1.04x, D 1.26-1.31x.
- use: the size of a handle counts (fewest bytes): **D** (`curl-015`). Gain over A 2.0x, B 2.0x, C 5.0x.
- Anything else: **C** (`mgba-084`), the best over all measured cases without special needs. Gain over A 1.40-1.65x.

## Notes

- See the path `arguments-passed-through-a-general-layer` for the way the arguments reach the function.
- B, C and D still test the number of the store, so a handle of another store is refused as before.
- C is right only if every change of an instance raises its version. The instance must stay in its place.
- D needs an entry in the table for each function when an instance is made.
- In D a changed export needs its new code in the one entry of the table; no handle has to be touched.
- The handles of C take 40 bytes against 16: when all data no longer fits the last cache, C was about 1.3x slower than B.
