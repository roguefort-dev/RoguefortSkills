# Several groups of a token kind

Problem: Ask for each token of a source text whether its kind belongs to each of three fixed groups.

Search words: bitmask, flags, classify, bit test

## Versions

- **A**: the kind is compared with each member of each group, one after the other
- **B**: three tables with a yes or no for each of the 256 kinds
- **C** `haproxy-097`: one table of 256 bytes with one bit for each group; one load answers all three questions
- **D** `dolphin-173`: three sets of 256 bits, four words each

## Go straight to

- size: any: **C** (`haproxy-097`). Gain over A 4.1-14x, B 1.99-2.0x, D 1.90-2.0x.

## Notes

- See the path `group-of-a-token-kind` if only one group is asked about.
- C has room for eight groups in a byte.
