# Insert into a list that grows

Problem: Insert items one by one into a list that starts empty.

Search words: dynamic array

## Versions

- **A**: a full array is copied to one of twice the size, then the tail moves to make the gap
- **B**: the same in one step: front and tail are copied to their final places
- **C**: an array that grows by 16 places each time, then the tail moves
- **D**: the same growth, front and tail copied to their final places
- **E**: the growing array of the library with its insert function
- **F** `seastar-001`: a ring with a power of two as size; the shorter side moves
- **G** `dotnet-033`: only for insertions at the front: items are appended, and the array is reversed once at the end. Not if the list is read before the last insertion.

## Go straight to

- size: about a dozen items: **D**. Gain over A 1.46-1.89x, B 1.38-2.0x, C 0.99-1.02x, E 1.77-2.4x, F 1.03-1.99x, G 1.25-1.67x.
- size: 200 items or more; order: always at the front: **G** (`dotnet-033`). Gain over A 4.8-472x, B 4.8-472x, C 5.4-21x, D 5.1-20x, E 5.0-472x, F 0.91-2.8x.
  - If the list is read before the last insertion: **F** (`seastar-001`). Gain over A 5.2-167x, B 5.1-167x, C 5.8-21x, D 5.5-20x, E 5.4-167x.
- size: 200 items or more, about 64 bytes each; order: at random places: **F** (`seastar-001`). Gain over A 1.55-1.82x, B 1.57-1.81x, C 1.81-2.1x, D 1.75-2.0x, E 1.60-1.87x.
- size: 200 items or more; order: near the end, or small items at random places: **A**. Gain over B 0.99-1.03x, C 1.09-1.53x, D 1.08-1.54x, E 0.76-1.10x, F 1.00-1.32x. Slower than E in "8 bytes, 20000 items, near the end" (compiled with AVX-512).
- Anything else: **F** (`seastar-001`), the best over all measured cases without special needs. Gain over A 0.76-167x. Slower than A in "8 bytes, 20000 items, anywhere" (compiled for plain x86-64).

## Notes

- Growth by a fixed number of places is only for lists that stay short: a long list is copied again and again.
