# Most frequent number tested first

Problem: Read a table of small whole numbers: one marker means "not known yet", every other number is scaled to a float, and zero is by far the most frequent one.

Search words: frequency, sentinel, branch prediction

## Versions

- **A**: each entry is read and compared with the marker, then read again and scaled
- **B**: the entry is read once, compared with the marker and scaled
- **C** `pebble-106`: the entry is read once and compared with zero first, then with the marker, then scaled

## Go straight to

- rate: half of the entries are zero, in no order: **A**. Gain over B 0.99-1.02x, C 4.2-4.5x.
- rate: 95% of the entries are zero: **C** (`pebble-106`). Gain over A 0.97-1.43x, B 0.97-1.44x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The test for zero is a branch. With half of the entries zero, in no order, the processor guesses it wrong again and again.
- With 95% zeros the gain was there only in the build without AVX2; in the other one all three took the same time.
- If other threads fill the table, read an entry only once: it can change between two reads.
