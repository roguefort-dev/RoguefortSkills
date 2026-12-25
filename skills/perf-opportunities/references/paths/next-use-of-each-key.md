# Next use of each key

Problem: Find for each event of a trace the place where the same key comes again.

Search words: hash table, last access, reuse distance

## Versions

- **A**: a list of all places is collected for each key, and the next one is taken from it
- **B**: pairs of key and place are sorted, and neighbours with the same key give the answer
- **C** `caffeine-014`: one pass from the end, with a hash table that holds the last seen place of each key
- **D** `caffeine-014` + `envoy-039`: the same pass, over an array that holds only the keys. Needs a storage order of its own.
- **E** `caffeine-014` + `envoy-039`: the keys are copied out of the events first, then the same pass

## Go straight to

- size: any: **C** (`caffeine-014`). Gain over A 2.4-7.4x, B 1.89-4.2x, D 0.93-1.05x, E 1.05-1.32x.

## Notes

- If the keys are small numbers, a plain array can take the place of the hash table.
