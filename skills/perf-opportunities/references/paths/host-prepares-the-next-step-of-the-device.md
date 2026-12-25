# Host prepares the next step of the device

Problem: The device computes a row of steps, and the host prepares the next step and reads the results.

Search words: fence, pipelining, overlap, cpu gpu sync

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the host waits right after it has handed over a step, then prepares the next one
- **B** `dolphin-236`: the host prepares the next step first and waits only where it reads a result

## Go straight to

- use: the host has about as much work for a step as the device: **B** (`dolphin-236`). Gain over A 2.0x.
- use: the host has nothing to prepare: **A**. Gain over B 1.00x.
- Anything else: **B** (`dolphin-236`), the best over all measured cases without special needs. Gain over A 1.00-2.0x.

## Notes

- See the path `results-of-several-channels-read-by-the-host` if several results are needed at the same time.
- See the path `finished-commands-and-other-host-work` if the commands themselves are still being recorded.
- What the host prepares must not change memory that the running step still reads.
