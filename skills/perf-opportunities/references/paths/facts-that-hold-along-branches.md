# Facts that hold along branches

Problem: Follow facts about values through nested branches of a program; where two branches meet, keep only what holds in both.

Search words: abstract interpretation, snapshot, dataflow, undo

## Versions

- **A**: a hash map of all facts, copied at each branch
- **B**: an array with a place for each value, copied at each branch and compared place by place where branches meet
- **C** `pebble-003`: a binary tree whose unchanged nodes are shared between the copies; where branches meet, shared parts are skipped
- **D** `kafka-118`: the same with 16 children for each node
- **E** `esbuild-024`: one array for all facts, and a small table for each open branch with what differs there; a question asks the tables from the inside out. Not if several branches are followed side by side and not one inside the other.
- **F** `libjxl-076`: one array that is changed in place, and a log of old values, which are put back at the end of a branch. Not if several branches are followed side by side and not one inside the other.

## Go straight to

- size: up to about 1,000 values: **B**. Gain over A 15-93x, C 5.5-21x, D 3.0-8.5x, E 2.6-12x, F 0.98-4.3x.
- size: about 20,000 values: **F** (`libjxl-076`). Gain over A 1337-1416x, B 16x, C 12-13x, D 5.3-5.8x, E 2.4-2.5x.
  - If several branches are followed side by side and not one inside the other: **D** (`kafka-118`). Gain over A 243-251x, B 2.8-3.1x, C 2.2-2.3x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 15-93x.

## Notes

- See the path `sets-that-follow-branches` if where branches meet, the sets are united.
- All versions but A need the values numbered from 0, and one number that means "nothing known".
- B costs the same for few and for many new facts, so with few new facts for each branch F overtakes it earlier.
- C and D make new nodes at each change; the old ones are freed all at once at the end.
- In E and F the branches must be left in the reverse order in which they were entered, one at a time.
