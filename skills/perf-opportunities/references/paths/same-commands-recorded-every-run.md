# Same commands recorded every run

Problem: A program records the same or nearly the same list of a few thousand small dispatches for the device again in every run.

Search words: command buffer, descriptor set, bind, vulkan

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: every dispatch writes its descriptors, then sets pipeline, descriptors and push constants
- **B** `dolphin-123` + `sqlite-052`: each dispatch keeps its descriptor set from run to run; it is written only if its buffers differ or the counter of destroyed buffers has moved
- **C** `dolphin-123` + `sqlite-052`: the same, and pipeline, descriptors and push constants are set only if they differ from the dispatch before
- **D**: no descriptor sets: the buffers are pushed into the commands for every dispatch
- **E** `dolphin-083`: the whole list is compared with the one of the last run; if it is equal, the kept commands are handed over again, or else recorded as in B
- **F** `dolphin-083`: the same, but a hash of the list is compared
- **G** `dolphin-083`: the same, but only a number is compared, which the program raises with each change of the list. Not if nothing tells the program that the list has changed.

## Go straight to

- rate: the list is the same in every run: **E** (`dolphin-083`). Gain over A 1.58-1.61x, B 1.43-1.44x, C 1.13-1.43x, D 1.64-1.67x, F 1.02x, G 0.98-1.00x.
- rate: something in the list changes in every run; order: most dispatches use pipeline, buffers and constants of the one before: **C** (`dolphin-123` + `sqlite-052`). Gain over A 2.1x, B 1.93x, E 1.99x, G 2.9x.
- Anything else: **E** (`dolphin-083`), the best over all measured cases without special needs. Gain over A 1.04-1.61x.

## Notes

- See the path `draws-that-change-a-few-settings` if pictures are drawn and only a few settings change between draws.
- The times end when the device is done. Its own work is a large part of them; the time of the host alone falls much further with kept commands.
- Kept commands end with any buffer they name, and they must not be handed over again while they still run.
- If changes are rare but do happen, keep the commands and record as in C when they do not fit. This mix was not measured.
- Two different lists with one hash would run the wrong commands in F.
