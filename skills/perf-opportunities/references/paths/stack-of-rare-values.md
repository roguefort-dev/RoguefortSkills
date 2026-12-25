# Stack of rare values

Problem: Walk through a tree and keep a value of 40 bytes for those open levels that need one.

Search words: sentinel, null object, default, override, exception list

## Versions

- **A**: a stack with a full place for each level, empty or filled
- **B** `clickhouse-070`: a stack of flags, one for each level, and a second stack that holds only the values
- **C** `clickhouse-070` + `sqlite-103`: the same with an entry at the bottom, so that reading the flag of the innermost level needs no test for an empty stack
- **D**: one stack that holds only the values, each with the number of its level

## Go straight to

- size: any: **A**. Gain over B 0.98-1.22x, C 0.94-1.11x, D 0.94-1.09x.

## Notes

- See the path `top-of-a-stack-read-often` if a small state for each level is read all the time.
- The gain of B to D is memory: a level without a value takes a byte in B and C, nothing in D, and a full place in A. It is worth it for deep trees, or many stacks at once. With few values C and D took about the time of A; B was slower in deep trees.
- C must still stop when a tree closes more levels than it opened. Here a test does that.
