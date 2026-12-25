# Rare checks in generated code

Problem: Generated code: each block begins with three checks that nearly never fail.

Search words: code cache, cold path, guard

## Versions

- **A**: the checks stand in every block, with a jump to one place for all failures
- **B** `flycast-159`: the checks stand in one shared routine that every block calls first

## Go straight to

- size: any: **A**. Gain over B 0.99-1.25x.

## Notes

- See the path `size-of-generated-blocks` if every block sets the same state.
- The shared routine made the blocks about a quarter smaller and was not faster with up to 8,000 blocks. Take it only if the memory for code is short, or the checks are much longer than these.
