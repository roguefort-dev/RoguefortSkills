# Values in registers during calls

Problem: Generated code keeps values in registers that a called helper may overwrite, and has to bring them through several calls.

Search words: callee-saved, spill, calling convention, reload

## Versions

- **A**: the registers are pushed before each call and popped after it, and written back at the end
- **B** `duckstation-057`: each value is written to its place in memory once, before the first call; later code reads it from there

## Go straight to

- size: any: **A**. Gain over B 0.94-0.95x.

## Notes

- See the path `more-values-than-kept-registers` if the question is which registers the values should live in.
- See the path `call-from-translated-code` if the work of the helper is small enough to be written into the block.
- B is right only if the helpers do not change the places in memory, or if they shall see and change the values there.
