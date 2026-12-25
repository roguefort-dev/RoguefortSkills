# Leave a generated block

Problem: A block of generated code ends and goes on in the dispatcher or in the next block, and never comes back.

Search words: tail call, threaded code, block linking, return stack

## Versions

- **A**: a call instruction; the return address on the stack is dropped at the target
- **B** `duckstation-215`: a plain jump instruction

## Go straight to

- size: any: **B** (`duckstation-215`). Gain over A 1.86-3.0x.

## Notes

- Each call without its return puts one wrong entry on the return stack of the processor; the real returns that follow are then predicted wrongly.
