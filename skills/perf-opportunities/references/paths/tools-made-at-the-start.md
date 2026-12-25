# Tools made at the start

Problem: A program has 50 tools, each with a table of 256 numbers, and a run uses some of them.

Search words: binary size, startup, rodata, constexpr

## Versions

- **A**: all tools are built at the start
- **B** `dolphin-213`: each tool is built when it is used for the first time. Not if the first use of a tool must not take longer than the next ones.

## Go straight to

- hits: a run uses few of the tools (1 of 50): **B** (`dolphin-213`). Gain over A 8.8-19x.
  - If the first use of a tool must not take longer than the next ones: **A**.
- hits: a run uses all of them: **A**. Gain over B 1.30-1.47x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `table-made-at-first-use` if the question is how to see that a table is ready.
- See the path `table-of-functions-mostly-unread` if the entries of one table are addresses that follow from a plan.
- With several threads the first use needs a once-function of the language.
