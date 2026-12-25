# Neighbouring constants stored by generated code

Problem: Generated code stores several small constants side by side in memory.

Search words: store merging, immediate, coalesce, write combining

## Versions

- **A**: one store of 2 bytes for each constant
- **B** `dolphin-114`: two neighbouring constants are one store of 4 bytes

## Go straight to

- size: any: **B** (`dolphin-114`). Gain over A 1.75x.

## Notes

- Only for memory that no device and no other thread watches between the stores.
