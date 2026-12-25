# Order of 64 bit keys

Problem: Give the numbers of the items of a list in the order of the lowest 50 bits of a 64-bit key, by five passes of 10 bits over a list of indices.

Search words: radix sort, morton, argsort, scatter

## Versions

- **A**: each pass reads its digit from the key through the index
- **B** `meshopt-081`: each pass first copies the digits of all keys to an array of 16-bit numbers, and reads them there through the index

## Go straight to

- size: any: **A**. Gain over B 0.94-1.14x.

## Notes

- See the path `order-of-float-keys` for keys of 32 bits; there key and index fit into one word.
- Keys that use all 64 bits need seven passes; both versions then grow alike. A sort by comparison was not measured here.
