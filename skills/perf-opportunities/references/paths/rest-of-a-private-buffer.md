# Rest of a private buffer

Problem: A thread takes memory for objects from its private buffer; an object does not fit into the rest: throw the rest away, or take this object from the shared area?

Search words: tlab, bump allocator, waste, garbage collection

## Versions

- **A**: the rest is thrown away and a new buffer taken
- **B** `dotnet-208`: if more than 1/64 of the buffer is left, the object goes to the shared area and the buffer is kept
- **C** `dotnet-208`: the same with 1/8 of the buffer
- **D** `h2o-025`: objects above 1/8 of the buffer always go to the shared area
- **E**: the same as B, but the limit doubles with each object that did not fit

## Go straight to

- use: time, one thread: **A**. Gain over B 1.00-1.24x, C 1.00-1.06x, D 1.17-1.61x, E 1.00-1.16x.
- use: bytes lost; size: a buffer of 8 KB with some objects of 1 KB and more (fewest of 100): **D** (`h2o-025`). Gain over A 55-129x, B 1.13-1.57x, C 4.1-9.8x, E 1.43-3.5x.
- use: bytes lost; size: a buffer of 64 KB with some objects of 1 KB and more (fewest of 100): **B** (`dotnet-208`). Gain over A 12-22x, C 12-13x, D 2.6-12x, E 1.76-5.2x.
- use: visits to the shared area; size: some objects of 1 KB and more (fewest of 1000): **A**. Gain over B 1.02-2.4x, C 0.97-1.20x, D 1.00-3.6x, E 1.01-1.85x.

## Notes

- With small objects only, all versions lose next to nothing and visit the shared area about equally often; D still pays for its test of the size.
- The time was measured with one thread, where a visit to the shared area costs little. With many threads the number of visits counts for more.
- In B an object that does not fit can come again and again while the rest is just above the limit; E ends that.
- An object that is larger than the whole buffer goes to the shared area in every version.
- Not exactly the same result: within the places of the objects.
