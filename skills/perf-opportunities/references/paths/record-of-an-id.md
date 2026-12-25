# Record of an id

Problem: From the id of an object to its record, when objects lie in groups and tables and an id may be gone.

Search words: entity, component, ecs

## Versions

- **A**: the id gives group and row, the group gives its table, the table gives the record
- **B**: a hash map from the id to the place of the record
- **C** `bevy-084`: the table of ids holds the final table and row; whoever moves a record corrects it
- **D** `entt-021`: the list of ids already holds table and row for each id. Not if the ids are not kept in a list that is used again.

## Go straight to

- size: any: **D** (`entt-021`). Gain over A 2.4-5.1x, B 4.2-7.1x, C 1.55-2.6x.
  - If the ids are not kept in a list that is used again: **C** (`bevy-084`). Gain over A 1.54-1.95x, B 2.7x.

## Notes

- See the path `small-value-of-an-id` if the ids have small values of their own and no tables.
- See the path `few-records-for-many-numbers` if the numbers are plain, and most of them have no record.
- The stored places in a list (`entt-021`) are wrong after a record has moved: keep a version number and make them anew if it changed.
