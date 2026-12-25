# Memory access in translated code

Problem: Carry out the loads and stores of a program for another processor in translated code; most addresses are plain memory, a few belong to a device.

Search words: fastmem, page fault, memory map, bounds check

## Versions

- **A**: every load and store calls a function that finds the memory
- **B** `pcsx2-011`: a look-up in a table of pages stands in the code; the call for all other addresses stands behind it at each place
- **C** `pcsx2-011`: the same, but all places jump to one shared piece of code for the call
- **D** `duckstation-333`: the whole address range of the program is reserved, so a load is one instruction relative to its start; an address of a device causes a fault. Not if you cannot reserve the whole address range of the program and handle a fault in your own process.
- **E**: every load and store calls a function, although the address is a constant in the program
- **F** `pcsx2-011`: the look-up stands in the code, although the address is a constant in the program
- **G** `duckstation-052`: a constant address is looked up while translating, and the code reads the memory directly
- **H** `duckstation-052` + `duckstation-333`: the same, but through the reserved range. Not if you cannot reserve the whole address range of the program and handle a fault in your own process.

## Go straight to

- hits: all addresses are plain memory: **D** (`duckstation-333`). Gain over A 6.7-8.0x, B 1.91-2.5x, C 1.40-1.63x.
  - If you cannot reserve the whole address range of the program and handle a fault in your own process: **C** (`pcsx2-011`). Gain over A 4.1-5.7x, B 1.17-1.82x.
- hits: about 1 in 20 of the accesses goes to a device: **C** (`pcsx2-011`). Gain over A 3.5x, B 1.15-1.16x.
- use: the address is a constant in the program: **G** (`duckstation-052`). Gain over E 5.5x, F 1.48x, H 1.00-1.01x.

## Notes

- See the path `translated-loop-in-machine-code` for the way the rest of the program is translated.
- D and H were not measured with accesses to a device. There a fault costs far more than a call: replace the place that faulted by a call at once.
- The memory behind a constant address must stay where it is, or the code must be thrown away when it moves.
