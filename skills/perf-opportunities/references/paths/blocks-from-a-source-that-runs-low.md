# Blocks from a source that runs low

Problem: Take many blocks from a source that gives neighbouring blocks for one request, or nothing if it has no run of that length.

Search words: bulk allocation, extent, contiguous, buddy

## Versions

- **A**: one block for each request
- **B**: always 64 blocks for each request; a refusal is taken as the end. Not if the free blocks may lie in short runs or run out.
- **C** `seastar-047`: 64 blocks; if that is refused, one single block, then 64 again
- **D** `dotnet-211`: 64 blocks; after each refusal half as many, down to one
- **E** `dotnet-211`: the same, but the next request starts with the size that worked; every 16th starts with 64 again
- **F** `netty-061`: the size is halved at each refusal and doubled only after four requests that worked at once

## Go straight to

- shape: plenty of free blocks in long runs: **C** (`seastar-047`). Gain over A 16x, B 1.00x, D 1.00x, E 1.00x, F 1.00x.
- shape: free blocks in runs of 1 to 40: **E** (`dotnet-211`). Gain over A 13x, B 12x, C 24x, D 1.35x, F 1.05x.
- shape: nearly nothing left, in runs of 1 to 6: **F** (`netty-061`). Gain over A 1.79x, B 1.70x, C 3.5x, D 4.5x, E 1.09x.
- Anything else: **F** (`netty-061`), the best over all measured cases without special needs. Gain over A 1.79-16x.

## Notes

- See the path `large-memory-taken-in-pieces` if a refused request is much dearer than one that works.
- These are counted requests with an assumed price: 1 us for a request, whether it works or not, and 0.05 us for a block.
- Only a refused request for a single block means that nothing is left.
- Not exactly the same result: within the length of the pieces: A gets single blocks, the others pieces of up to 64 neighbours.
