# Small value of an id

Problem: Find the small value of an id with a generation that must match, or notice that it has none.

Search words: sparse set, entity, handle, component

## Versions

- **A**: an array by id with a flag and a place, then the entry with generation and value
- **B** `seastar-039`: the same, but one place that is never used means "none" in place of the flag
- **C** `entt-020`: the array by id also holds the generation, so the test ends there
- **D** `bevy-054`: the array by id holds generation and value themselves
- **E** `bevy-054`: the same, with the answer chosen without a branch

## Go straight to

- size: any: **E** (`bevy-054`). Gain over A 1.94-6.2x, B 2.0-6.1x, C 1.94-6.1x, D 0.96-1.16x.

## Notes

- See the path `record-of-an-id` if the records lie in tables.
- See the path `few-records-for-many-numbers` if there are also loops over all values.
- D and E use one value as the mark for "none": it cannot be stored.
