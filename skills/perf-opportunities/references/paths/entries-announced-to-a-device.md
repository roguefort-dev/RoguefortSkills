# Entries announced to a device

Problem: Fill entries of the queue of a device and tell the device through a register that they are there.

Search words: doorbell, descriptor ring, mmio, tail pointer, nic

## Versions

- **A**: for each entry two registers are read (what the device can do, how far it is), then the entry is written and a third register tells the device
- **B**: what the device can do is read once at the start; one read and one write of a register for each entry
- **C**: one read for each entry, one write after the whole burst
- **D** `dpdk-138`: one read and one write for each burst
- **E** `dpdk-138`: no read: a mark in each entry in memory says whether the device is done with it; one write for each burst. Not if the device does not write into memory how far it is.
- **F** `dpdk-138`: the same, with a write after every 64 entries and at the end of the burst. Not if the device does not write into memory how far it is.
- **G** `dpdk-138` + `dolphin-237`: marks in memory; nothing is told before 32 entries wait, or the first one has waited for a time limit. Not if the device does not write into memory how far it is. Not if a few entries may not wait until more have come.

## Go straight to

- use: few register accesses count; size: bursts of 1 to 4 entries (fewest for each entry): **G** (`dpdk-138` + `dolphin-237`). Gain over A 63-96x, B 42-64x, C 30-63x, D 12-63x, E 6.0-32x, F 6.0-32x.
  - If the device does not write into memory how far it is: **D** (`dpdk-138`). Gain over A 1.50-6.0x, B 1.00-4.0x, C 1.00-2.5x.
- use: few register accesses count; size: bursts of 32 entries or more (fewest for each entry): **E** (`dpdk-138`). Gain over A 96-12295x, B 64-8197x, C 33-4098x, D 2.0x, F 1.00-64x, G 1.00x.
  - If the device does not write into memory how far it is: **D** (`dpdk-138`). Gain over A 48-6148x, B 32-4098x, C 16-2049x.
- use: the work of the processor counts; size: bursts of 1 to 4 entries (fewest cycles an entry): **G** (`dpdk-138` + `dolphin-237`). Gain over A 19x, B 11x, C 9.2-11x, D 3.3-11x, E 1.49-3.3x, F 1.49-3.3x.
  - If the device does not write into memory how far it is: **D** (`dpdk-138`). Gain over A 1.71-5.6x, B 1.00-3.3x, C 1.00-2.8x.
- use: the work of the processor counts; size: bursts of 32 entries or more (fewest cycles an entry): **D** (`dpdk-138`). Gain over A 17-24x, B 10-14x, C 7.9-11x, E 0.88-1.15x, F 0.88-1.19x, G 0.88-1.15x. Slower than E in "bursts of 32, one every 30720 cycles: processor", F in "bursts of 32, one every 30720 cycles: processor", G in "bursts of 32, one every 30720 cycles: processor".
- use: entries must be finished soon; size: bursts of up to 32 entries (fewest cycles): **E** (`dpdk-138`). Gain over A 1.39-4.2x, B 1.20-2.6x, C 1.20-4.0x, D 1.05-1.20x, F 1.00x, G 1.00-12x.
- use: entries must be finished soon; size: bursts of 256 entries or more (fewest cycles): **F** (`dpdk-138`). Gain over A 11-18x, B 6.5-11x, C 11-18x, D 1.68-2.5x, E 1.78-2.7x, G 1.78-2.7x.
  - If the device does not write into memory how far it is: **D** (`dpdk-138`). Gain over A 6.6-7.3x, B 3.9-4.3x, C 6.4-7.1x.

## Notes

- See the path `buffers-released-after-work-in-order` for the way back: how finished entries are confirmed.
- Nothing was timed: a model counted this. Assumed cycles of the processor: 200 to read a register, 60 to write one, 20 to fill an entry, 3 on average to look at a mark in memory; the device needs 900 to notice a write and 25 for each entry.
- The entries must be visible to the device before the register is written: a barrier belongs in between.
- G needs a clock or a call from outside, or the last entries stay unseen.
- The queue was never full in the model. If it can be, a program that reads how far the device is only once for each burst must cut the burst to the free places.
- Not exactly the same result: within the moment at which the device sees an entry.
