# Clear reused hash set

Problem: Count the different values of one group after the other with a hash set that is used again for each group.

Search words: distinct, group by

## Versions

- **A**: all slots are cleared before each group
- **B** `polars-031`: all slots are cleared, but a table more than four times too large is replaced by a new one
- **C**: a new table for each group, as large as its number of items asks for
- **D** `sqlite-052`: each slot also holds the number of the group that filled it; other numbers count as empty. Takes more memory.
- **E**: the places of the filled slots are kept in a list, and only these are cleared
- **F**: the memory stays, but each group uses and clears only a front part that fits its number of items

## Go straight to

- shape: one large group, then thousands of small ones: **F**. Gain over A 6.5-46x, B 1.01-2.2x, C 1.57-4.2x, D 0.97-2.3x, E 1.22-3.1x.
- shape: large and small groups in turn, or all about equal: **F**. Gain over A 1.15-2.0x, B 1.24-8.3x, C 1.96-6.2x, D 1.10-3.4x, E 1.10-3.8x.
- shape: a group with up to about 50,000 items but few different values, then small ones: **D** (`sqlite-052`). Gain over A 0.95-1.40x, B 0.93-1.42x, C 1.74-6.9x, E 0.98-1.67x, F 1.25-1.65x.
  - If memory is tight: **A**. Gain over B 0.97-1.02x, C 1.83-4.9x, E 1.00-1.19x, F 0.90-1.60x. Slower than F in "2,000 values in the largest group: large with few values, then small" (compiled for plain x86-64).
- shape: a group with about a million items but few different values, then small ones: **C**. Gain over A 1.71-1.87x, B 1.74-1.76x, D 2.0-2.1x, E 1.80-1.89x, F 2.6-2.8x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 0.62-46x. Slower than A in "1,000,000 values in the largest group: large with few values, then small" (compiled for plain x86-64).

## Notes

- See the path `mix-buses-silent-at-each-block` if the things to clear are large buffers, such as blocks of sound.
- See the path `set-cleared-for-each-scan` if the members are small whole numbers.
- The value that marks an empty slot (0 here) must not be a value of a group, or needs its own flag.
- When the number of D comes back to its start, clear all slots once.
- C and F take the size from the number of items; with many equal items the table is much larger than needed.
