# Saves around each item

Problem: Drawing commands save a state before each item and restore it behind it; only some items change something in the state.

Search words: canvas, state stack, copy-on-write, dirty

## Versions

- **A**: save copies the whole state onto a stack, restore takes it off
- **B** `jpegturbo-009`: save only counts; the state is copied at the first change after a save
- **C** `pebble-003`: the stack holds shared pointers with a count; each change makes a new copy of the state
- **D** `pebble-003` + `mgba-117`: the same, but a state with a single owner is changed in place
- **E** `jpegturbo-009`: one state; each change writes the old value into a list, and restore puts these values back

## Go straight to

- size: a state of 64 bytes; rate: up to a third of the items change it: **E** (`jpegturbo-009`). Gain over A 1.06-1.87x, B 0.97-1.07x, C 2.1-3.7x, D 1.92-3.5x.
- size: a state of 64 bytes; rate: every item changes it once or twice: **A**. Gain over B 1.16-1.33x, C 6.8-7.6x, D 6.1-6.9x, E 1.02-1.20x.
- size: a state of 64 bytes; rate: every item changes it ten times: **A**. Gain over B 1.53-1.69x, C 32-33x, D 5.9-6.3x, E 1.76-1.82x.
- size: a state of hundreds of bytes: **E** (`jpegturbo-009`). Gain over A 0.95-6.2x, B 1.18-4.2x, C 1.92-16x, D 1.75-6.8x.
- Anything else: **E** (`jpegturbo-009`), the best over all measured cases without special needs. Gain over A 0.55-6.2x. Slower than A in "state of 64 bytes, 100% of the items change it ten times, ns per item" (compiled with AVX-512).

## Notes

- See the path `states-saved-before-each-block` if a state is saved only for the case that a try fails.
- See the path `facts-that-hold-along-branches` if many saved states stay alive for long.
- See the path `sets-that-follow-branches` if the states of several arms are joined afterwards.
- See the path `state-of-a-search-that-branches` if the state is a long list that each branch extends.
- With hundreds of bytes and ten changes for each item A and E are equal.
- E grows with the number of changes between save and restore. It can note each field once for each save.
- The count of B needs a limit or a wide number if strangers write the commands: saves without a restore pile up in every version.
- With 64 bytes the time of A changed a lot from run to run. With one or two changes for each item A and E were each first once: take the one that fits the code better.
- If someone holds a state beyond its restore, only C and D fit, or a copy.
