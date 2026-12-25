# Changes to keys in steps

Problem: Work out the last value of each key after a series of steps that each set some keys.

Search words: fold, compaction, backward, last write

## Versions

- **A**: the steps are joined one after another into a growing list; each step first removes its keys from it
- **B** `nats-137`: one walk from the last step to the first; a hash set tells which keys have been seen
- **C** `nats-137`: one walk forwards; a hash table finds the entry of a key, which is written over
- **D** `rocksdb-004`: all entries go into one list, stable sort by key, the last one of each key stays
- **E** `nats-137` + `sqlite-052`: one walk from the last step; an array holds for each possible key the number of the round in which it was seen. Not if the keys are not small whole numbers.

## Go straight to

- shape: few different keys (about 20): **E** (`nats-137` + `sqlite-052`). Gain over A 5.0-33x, B 1.29-1.60x, C 1.47-1.76x, D 1.33-3.6x.
  - If the keys are not small whole numbers: **B** (`nats-137`). Gain over A 3.9-21x, C 1.08-1.19x, D 1.03-2.3x.
- shape: thousands of different keys: **E** (`nats-137` + `sqlite-052`). Gain over A 4.4-30x, B 1.08-1.28x, C 1.12-1.33x, D 0.93-1.32x.
  - If the keys are not small whole numbers: **D** (`rocksdb-004`). Gain over A 3.9-23x, B 0.97-1.18x, C 1.00-1.23x.
- Anything else: **B** (`nats-137`), the best over all measured cases without special needs. Gain over A 3.6-24x.

## Notes

- If a step can set a key twice, A keeps both entries, and B and E must also walk backwards inside the step; C and D are right as they are.
- The versions find the entries in different orders. As measured, each one sorts its result by key at the end.
- Steps that delete a key need an entry that says so, and it is left out only at the end.
- When the round number of E comes back to 0, clear the array once.
