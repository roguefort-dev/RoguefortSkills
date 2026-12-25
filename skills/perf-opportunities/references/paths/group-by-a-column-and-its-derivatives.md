# Group by a column and its derivatives

Problem: Count the rows of each group, when the group key is a column x and other values that are worked out from x alone.

Search words: aggregation, functional dependency

## Versions

- **A**: all three values are hashed and compared as the key
- **B**: the three values are joined into one text, which is the key
- **C**: only x is hashed and compared, but the other two values are still worked out for each row
- **D** `questdb-050`: a table of x and the count; the other two values are worked out at the end, once for each group

## Go straight to

- size: any: **D** (`questdb-050`). Gain over A 1.21-1.78x, B 15-168x, C 1.05-1.67x.

## Notes

- C and D are right only if the other values depend on x and on nothing else (no random number, no clock, no second column). Real numbers need care: 0 and -0 are equal as keys, but 1 / x tells them apart.
