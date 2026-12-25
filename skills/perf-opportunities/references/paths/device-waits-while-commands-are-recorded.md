# Device waits while commands are recorded

Problem: A program records many small steps for a graphics processor that depend on each other, and hands the commands over.

Search words: submission, command buffer, queue submit, batching

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: all steps are recorded, then handed over in one submission
- **B**: one submission for each step
- **C** `dolphin-237`: one submission for every 10 steps
- **D** `dolphin-237`: one submission for every 100 steps
- **E** `ggmlvk-039`: a small first submission, then larger and larger ones up to a limit
- **F** `ggmlvk-040`: a submission as soon as the estimated work of its steps reaches a target

## Go straight to

- use: the host computes something for each step before it records it: **E** (`ggmlvk-039`). Gain over A 1.06-1.49x, B 3.3-5.3x, C 1.08-1.37x, D 1.00-1.04x, F 1.01-1.13x.
- use: the host only records: **A**. Gain over B 6.0x, C 1.39x, D 1.00x, E 1.01x, F 1.15x.
- Anything else: **E** (`ggmlvk-039`), the best over all measured cases without special needs. Gain over A 0.99-1.49x.

## Notes

- See the path `finished-commands-and-other-host-work` if the commands are complete and the host has other work before it needs the result.
