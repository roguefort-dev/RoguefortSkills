# Finished entries of a full queue

Problem: A sender puts groups of entries into the queue of a device, takes finished ones back, and drops what finds no place.

Search words: tx ring, completion, reclaim, packet loss

## Versions

- **A**: before each group as many finished entries are taken back as the group needs
- **B** `jolt-013`: nothing is taken back until a group finds too few places, then everything that is finished
- **C** `dpdk-140`: everything that is finished is taken back before each group
- **D** `dpdk-140`: everything is taken back when less than a quarter of the places is free, and again before a group is cut short
- **E** `dpdk-140`: as C; if places are still missing, the device is asked for progress and the rest of the group is tried again. Not if the device cannot be asked for progress, or that call (about a microsecond) is too dear.
- **F** `dpdk-140`: as D, with the call for progress as in E. Not if the device cannot be asked for progress, or that call (about a microsecond) is too dear.

## Go straight to

- use: few drops count; size: the list of finished entries is shorter than the queue; rate: the device keeps up on average (fewest of a million): **E** (`dpdk-140`). Gain over A 142-268x, B 105-163x, C 17-30x, D 52-55x, F 1.74-2.8x.
  - If the device cannot be asked for progress, or that call (about a microsecond) is too dear: **C** (`dpdk-140`). Gain over A 4.7-15x, B 3.5-9.3x, D 1.84-3.0x.
- use: few drops count; size: the list of finished entries is shorter than the queue; rate: more comes than the device can send (fewest of a million): **E** (`dpdk-140`). Gain over A 40x, B 39x, C 38x, D 38x, F 1.01x.
  - If the device cannot be asked for progress, or that call (about a microsecond) is too dear: **C** (`dpdk-140`). Gain over A 1.04x, B 1.03x, D 1.01x.
- use: few drops count; size: the list of finished entries is as long as the queue (fewest of a million): **E** (`dpdk-140`). Gain over A 30x, B 30x, C 30x, D 30x, F 1.00x.
  - If the device cannot be asked for progress, or that call (about a microsecond) is too dear: **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- use: few looks at the shared list count (fewest for 1,000 steps): **B** (`jolt-013`). Gain over A 1.78-12x, C 1.78-12x, D 1.16-1.85x, E 1.88-12x, F 1.14-1.78x.

## Notes

- See the path `entries-announced-to-a-device` for the way in: how new entries are told to the device.
- Nothing was timed: a model counted this. A queue of 512 places, a list of 256 finished entries; the device stops when the list is full, and a call for progress makes it send up to 64 entries at once.
- The drops of A and B come mostly from the full list: it stops the device although entries wait. A list as long as the queue removes that cause without other code.
- Not exactly the same result: within the number of dropped entries, which is what the cases compare.
