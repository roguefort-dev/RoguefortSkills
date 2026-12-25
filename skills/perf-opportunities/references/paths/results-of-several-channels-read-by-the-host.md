# Results of several channels read by the host

Problem: The host copies the results of several channels from the device to its own memory and needs all of them together.

Search words: fence, readback, queue submit, vkwaitforfences

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each copy is handed over alone, and the host waits for it before the next one
- **B** `dolphin-236`: all copies are handed over one after the other, then the host waits for the last one
- **C** `seastar-095`: each copy has a fence, and the host waits for them from the last to the first
- **D** `flycast-126`: all copies stand in one command buffer, which is handed over once, with one wait

## Go straight to

- size: any: **D** (`flycast-126`). Gain over A 4.1x, B 2.2x, C 2.3x.

## Notes

- See the path `host-prepares-the-next-step-of-the-device` if the host has other work meanwhile.
- See the path `results-read-by-the-host` for the kind of memory.
- Timed with 8 copies of 16 KB. All of them went to one queue, which works in order, so that the last fence stands for all.
