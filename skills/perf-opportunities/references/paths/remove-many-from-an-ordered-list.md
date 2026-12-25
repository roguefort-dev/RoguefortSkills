# Remove many from an ordered list

Problem: Take a given set of items out of a list.

Search words: bulk remove, compact, retain

## Versions

- **A**: each item is searched from the front and taken out; everything behind it moves up
- **B** `bevy-002`: the same from the back: the last item first, searched from the end
- **C**: one pass over the list; for each entry the names of the leaving items are searched one by one
- **D** `envoy-011`: one pass over the list with a hash set of the leaving items; the rest moves to the front
- **E** `envoy-011` + `duckdb-001`: the same with one bit for each possible number. Not if the items are not small whole numbers.
- **F** `envoy-011` + `duckdb-001`: the same bits, each entry is written and the place moves on without a branch. Not if the items are not small whole numbers.
- **G** `entt-056`: each item is searched, and the last one of the list goes into its place. Not if the rest must stay in its order.
- **H** `entt-016`: one pass with bits; items from the end fill the holes. Not if the rest must stay in its order. Not if the items are not small whole numbers.

## Go straight to

- size: one item leaves: **B** (`bevy-002`). Gain over A 1.02-1.39x, C 1.48-5.5x, D 3.3-7.8x, E 1.62-3.4x, F 1.30-3.9x, G 0.85-1.11x, H 1.61-3.0x. Slower than G in "256 items, one leaves, any order" (compiled for plain x86-64).
- size: a tenth or more of a list of about 16 items leaves: **F** (`envoy-011` + `duckdb-001`). Gain over A 1.45-4.9x, B 1.14-4.7x, C 0.61-3.0x, D 3.1-6.1x, E 0.83-2.7x, G 0.85-3.5x, H 1.12-3.3x. Slower than C in "16 items, all leave, list order" (compiled with AVX-512), E in "16 items, all leave, reverse" (compiled for plain x86-64), G in "16 items, all leave, list order" (compiled for plain x86-64).
  - If the items are not small whole numbers: **C**. Gain over A 0.83-7.8x, B 0.81-7.7x, D 1.90-7.1x, G 0.59-5.7x. Slower than A in "16 items, half leaves, reverse" (compiled with AVX-512), B in "16 items, a tenth leaves, list order" (compiled for plain x86-64), G in "16 items, a tenth leaves, any order" (compiled with AVX-512).
- size: a tenth or more of a list of hundreds of items or more leaves: **F** (`envoy-011` + `duckdb-001`). Gain over A 6.1-349x, B 2.2-484x, C 5.1-5.3x, D 3.4-13x, E 1.00-4.3x, G 4.8-348x, H 1.36-7.2x.
  - If the items are not small whole numbers: **D** (`envoy-011`). Gain over A 0.87-104x, B 0.35-118x, C 0.72-0.83x, G 0.67-102x. Slower than A in "256 items, a tenth leaves, list order" (compiled with AVX-512), B in "4096 items, all leave, list order" (compiled for plain x86-64), C in "256 items, a tenth leaves, reverse" (compiled with AVX-512), G in "256 items, a tenth leaves, list order" (compiled with AVX-512).
- Anything else: **D** (`envoy-011`), the best over all measured cases without special needs. Gain over A 0.13-104x. Slower than A in "4096 items, one leaves, any order" (compiled for plain x86-64).

## Notes

- See the path `take-excluded-ids-out` if both lists are sorted.
- See the path `names-of-removed-items` if the list holds names, and each removed item owns some of them.
- If an item stands in the list more than once, A, B and G take out only one of them, the other versions all.
- Not exactly the same result: within the order of the rest: G and H do not keep it.
