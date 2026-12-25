# Codes checked in batches

Problem: Translate codes through a table and report codes that lie outside of it.

Search words: lookup, bounds check

## Versions

- **A**: each code is tested before it is used
- **B** `arrow-100`: the largest code of 1,024 is found first; then they are translated without a test
- **C** `arrow-100`: the largest of all codes is found first
- **D** `zstd-079`: a wrong code reads entry 0 and is noted; the note is looked at after 1,024 codes

## Go straight to

- size: any: **A**. Gain over B 1.01-1.32x, C 1.04-1.32x, D 0.99-1.40x.

## Notes

- See the path `all-codes-below-a-limit` if the codes are only tested.
- Codes with a sign need the smallest one as well.
- D needs a table with at least one entry.
- The codes were all right, so the processor always predicted the branch of A. The look-ups take the time, and the other versions only add work to them.
- B and C read the codes twice: nobody may change them in between.
- Not exactly the same result: within what is written before a mistake is reported.
