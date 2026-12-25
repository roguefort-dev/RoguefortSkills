# Label sets as keys

Problem: Group rows by a set of text labels.

Search words: dictionary, metrics, series, fingerprint

## Versions

- **A**: the labels of a row are joined into one text with a separator
- **B**: the labels joined with a byte for the length before each one
- **C** `envoy-046`: each label gets a number in the order of arrival; the key is the row of numbers, small numbers in fewer bytes
- **D** `envoy-046`: a first look at a sample of rows gives the smallest numbers to the most frequent labels
- **E** `pebble-076`: a fixed number of 4 bytes for each label

## Go straight to

- use: the time to group the rows counts: **A**. Gain over B 0.96-1.05x, C 1.11-1.89x, D 1.11-1.96x, E 1.05-1.84x.
- use: the keys are turned back into text: **A**. Gain over B 1.54-3.5x, C 1.52-4.1x, D 1.53-3.8x, E 1.43-3.6x.
- use: the memory of the keys counts (fewest bytes per group): **D** (`envoy-046`). Gain over A 1.32-9.2x, B 1.32-9.2x, C 1.00-1.05x, E 1.15-2.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In A, a label that contains the separator makes two different sets look equal. The byte in B holds lengths up to 255.
- C to E keep a table from label to number, which must live as long as the keys.
- The labels of all rows must stand in the same order, or equal sets get different keys.
