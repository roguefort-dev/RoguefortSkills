# Small items with a dispatch each

Problem: Many small items (channels, blocks) need the same work on the device, only some of them may be active, and the others must keep their old output.

Search words: batch, push constant, indirect dispatch, workgroup

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a dispatch for each active item, with its number in a push constant; pipeline and buffers are set each time. Not if only the device knows which items are active.
- **B**: the same, but pipeline and buffers are set once. Not if only the device knows which items are active.
- **C** `vkfft-034`: one dispatch over all items without a test; the item number comes from the number of the workgroup (only if all are active)
- **D** `vkfft-034`: one dispatch over all items; a workgroup looks up a flag and leaves if its item is not active
- **E** `vkfft-034`: one dispatch over the active items; the host writes a list of them, and the workgroup looks its item up there. Not if only the device knows which items are active.
- **F** `ffx-046`: a first dispatch writes the list and the size of the second one, which is started indirectly

## Go straight to

- rate: all items are active: **C** (`vkfft-034`). Gain over A 2.9-45x, B 1.93-23x, E 1.00-1.12x, F 1.04-2.6x.
- size: up to a few hundred items; rate: about a quarter is active: **E** (`vkfft-034`). Gain over A 1.28-9.0x, B 1.05-5.0x, D 1.10-1.22x, F 2.4-2.9x.
  - If only the device knows which items are active: **D** (`vkfft-034`). Gain over F 2.1-2.5x.
- size: many thousands of items; rate: about a quarter is active: **E** (`vkfft-034`). Gain over A 41-65x, B 21-34x, D 1.09-2.2x, F 1.12-1.18x.
  - If only the device knows which items are active: **F** (`ffx-046`). Gain over D 0.92-1.96x.
- rate: about a quarter is active; use: recording, handing over and waiting count too: **E** (`vkfft-034`). Gain over A 1.49-9.9x, B 1.08-4.7x, D 1.01-1.24x.
  - If only the device knows which items are active: **D** (`vkfft-034`).

## Notes

- See the path `dear-work-for-a-few-items` if single lanes, not whole workgroups, have nothing to do.
- One dispatch for all is right only if the items do not depend on each other.
- The number of workgroups in one dispatch has a limit, so very many items need several dispatches.
