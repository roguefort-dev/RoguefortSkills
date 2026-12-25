# Chunks of items from a source

Problem: Hand out the items of a source in chunks of a size that the caller gives; the source may end early.

Search words: iterator, generator

## Versions

- **A**: each chunk is an array of the full size from the start
- **B** `kafka-058`: the first chunk starts with room for 4 items and doubles; later chunks have the full size at once

## Go straight to

- size: the source ends long before the first chunk is full: **B** (`kafka-058`). Gain over A 1.94-317x.
- size: the source fills at least one chunk: **A**. Gain over B 1.02-2.2x.
- Anything else: **B** (`kafka-058`), the best over all measured cases without special needs. Gain over A 0.46-317x. Slower than A in "chunks of 1000000 from a generator of 1000000" (compiled for plain x86-64).

## Notes

- See the path `items-of-a-source-into-one-array` if all items go into one array.
