# Finished commands and other host work

Problem: The commands for a graphics processor are complete, and the host does other work before it waits for the result.

Search words: submission, flush, queue submit, overlap

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the commands are handed over when the host starts to wait
- **B** `melonds-053`: the commands are handed over before the other work

## Go straight to

- size: any: **B** (`melonds-053`). Gain over A 1.01-1.98x.

## Notes

- See the path `device-waits-while-commands-are-recorded` if the question is into how many submissions the steps are cut.
