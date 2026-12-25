# Group items by key

Problem: Build, for each key, the list of its items.

Search words: group by, csr, counting sort, multimap

## Versions

- **A**: a growing list of its own for each key
- **B** `yyjson-052`: a list for each key, reserved at twice the average length, the rest given back at the end
- **C** `yyjson-052`: the same, but the rest is kept. Takes more memory.
- **D** `meshopt-078`: items counted for each key, counts turned into start places, all items put into one array; the starts move while it is filled
- **E** `duckdb-021` + `meshopt-078`: the same with a second array for the places to write to
- **F**: linked lists: one array of heads and one of links, filled from the last item to the first. Not if the lists are read often after they are built.
- **G** `brotli-002`: linked lists with heads and links in one array, items appended as they come. Not if the lists are read often after they are built.

## Go straight to

- size: any: **F**. Gain over A 2.9-42x, B 2.1-42x, C 1.87-22x, D 1.98-3.1x, E 1.63-3.2x, G 1.70-3.2x.
  - If the lists are read often after they are built:
    - Compiled for plain x86-64: **E** (`duckdb-021` + `meshopt-078`). Gain over A 1.49-16x, B 1.05-19x, C 0.94-9.6x, D 1.01-1.27x.
    - Compiled with AVX-512 allowed: **D** (`meshopt-078`). Gain over A 1.19-15x, B 0.87-18x, C 0.78-9.3x, E 0.87-1.07x. Slower than B in "build, 3000000 items, 256 keys" (compiled with AVX-512), C in "build, 3000000 items, 256 keys" (compiled with AVX-512), E in "build, 3000 items, keys near each other" (compiled with AVX-512).

## Notes

- See the path `items-of-each-key-read-in-order` for the time to read the lists.
- See the path `append-to-rows-of-a-packed-table` if items still arrive after the first reading.
- See the path `notes-of-each-member` if the lists are built and then asked for some or all keys.
- The counted forms and F need all items before the first list can be used.
