# Facts that hold along branches

Problem: Follow facts about values through nested branches of a program; where two branches meet, keep only what holds in both.

## Versions

- **A**: a hash map of all facts, copied at each branch
- **B**: an array with a place for each value, copied at each branch and compared place by place where branches meet
- **C** `pebble-003`: a binary tree whose unchanged nodes are shared between the copies; where branches meet, shared parts are skipped
- **D** `kafka-118`: the same with 16 children for each node
- **E** `esbuild-024`: one array for all facts, and a small table for each open branch with what differs there; a question asks the tables from the inside out. Not if several branches are followed side by side and not one inside the other.
- **F** `libjxl-076`: one array that is changed in place, and a log of old values, which are put back at the end of a branch. Not if several branches are followed side by side and not one inside the other.

## Go straight to

- size: up to about 1,000 values: **B**. Gain over A 24-123x, C 4.8-16x, D 2.9-6.6x, E 2.6-12x, F 0.98-4.1x.
- size: about 20,000 values: **F** (`libjxl-076`). Gain over A 1921-1929x, B 15x, C 10-12x, D 4.8-5.4x, E 2.1-2.2x.
  - If several branches are followed side by side and not one inside the other: **D** (`kafka-118`). Gain over A 357-399x, B 2.7-3.1x, C 2.1-2.2x.
- Anything else: **B**, the best over all measured cases without special needs.

## Notes

- All versions but A need the values numbered from 0, and one number that means "nothing known".
- B costs the same for few and for many new facts, so with few new facts for each branch F overtakes it earlier.
- C and D make new nodes at each change; the old ones are freed all at once at the end.
- In E and F the branches must be left in the reverse order in which they were entered, one at a time.
