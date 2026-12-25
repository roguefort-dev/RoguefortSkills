# Key in the entry and in the object

Problem: Look up entries of a cache whose value lies in a second object that also holds the key.

Search words: tagged pointer, spin lock, pointer chasing, inline key

## Versions

- **A**: the entry holds the key, the place of the object, the weight and the state
- **B** `nginx-039`: the same, but the state lies in the low bits of the place, which is a multiple of 8
- **C** `tigerbeetle-041`: the entry holds no key; it is read from the object

## Go straight to

- size: any; use: speed counts: **A**. Gain over B 0.98-1.02x, C 1.03-1.10x.
- size: any; use: memory counts (fewest bytes): **C** (`tigerbeetle-041`). Gain over A 1.25x, B 1.25x.

## Notes

- See the path `fields-of-a-cache-entry` for fields that are not used.
- C needs the object for each comparison, also if the key is another one: that costs a load for entries that do not match.
