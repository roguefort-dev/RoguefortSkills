# Pins of a package

Problem: Keep known versions by name and version number: add one if it is not there, and look one up.

Search words: composite key, interning, entity

## Versions

- **A**: a map from the name to a map from the version to a record; the record is built first, and each map is searched three times
- **B**: the same two maps, one search in each, and a hash function of a few instructions. Not if strangers choose the names, since they can make many keys fall into the same place.
- **C** `dolphin-125` + `tigerbeetle-001`: one map with name and version as the key; one search finds the place for a new entry as well, and the record is built only then
- **D** `dolphin-125` + `tigerbeetle-001` + `envoy-015`: as C, with a hash function of a few instructions. Not if strangers choose the names, since they can make many keys fall into the same place.
- **E** `kafka-044` + `dolphin-125`: name and version are small numbers, packed into one 64-bit key, with a hash function of a few instructions. Not if names and versions have no small numbers that fit together into 64 bits. Not if strangers choose the names, since they can make many keys fall into the same place.

## Go straight to

- size: any: **E** (`kafka-044` + `dolphin-125`). Gain over A 6.7-24x, B 2.7-6.1x, C 3.1-6.8x, D 1.99-3.7x.
  - If names and versions have no small numbers that fit together into 64 bits: **D** (`dolphin-125` + `tigerbeetle-001` + `envoy-015`). Gain over A 2.8-7.0x, B 1.05-1.80x, C 1.27-2.1x.
    - If strangers choose the names, since they can make many keys fall into the same place: **C** (`dolphin-125` + `tigerbeetle-001`). Gain over A 1.95-3.5x.

## Notes

- See the path `choice-among-pins-of-a-package` if one of several entries of a name must be chosen by a condition that is slow to test.
- See the path `one-of-many-allowed-combinations` if a file has several values for each part and any fitting combination counts.
- C and D borrow the names, so the names must live as long as the map.
- E was timed with the numbers at hand. If names come as text, finding the number of a name is a search of its own.
