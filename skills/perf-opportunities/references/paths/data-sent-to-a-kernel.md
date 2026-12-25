# Data sent to a kernel

Problem: The host has new data for a compute kernel, sends it to a graphics card and starts the kernel.

Search words: upload, staging, resizable bar, pcie

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a staging buffer is made for each transfer, the copy is handed over, the host waits, then the kernel starts
- **B** `ffmpeg-249`: the same, but the staging buffer is kept
- **C** `ffmpeg-249`: kept staging buffer; copy, barrier and kernel go in one submission
- **D** `ffmpeg-249`: the copy runs on the transfer queue, and the kernel waits for its semaphore
- **E** `ncnnvk-029`: the host writes straight into device memory. Not if the host cannot write to device memory.
- **F**: the kernel reads the data from host memory over the bus
- **G**: the data stands in the command buffer (vkCmdUpdateBuffer)

## Go straight to

- size: a few hundred bytes: **E** (`ncnnvk-029`). Gain over A 7.8x, B 1.80x, C 1.16x, G 1.15x.
  - If the host cannot write to device memory: **G**. Gain over A 6.8x, B 1.57x, C 1.01x.
- size: 1 MB or more: **E** (`ncnnvk-029`). Gain over A 2.4-4.4x, B 1.40-1.60x, C 1.14-1.44x, D 1.41-1.47x, F 1.29-1.34x.
  - If the host cannot write to device memory: **C** (`ffmpeg-249`). Gain over A 1.79-3.8x, B 1.01-1.40x, D 1.02-1.05x, F 0.93-1.13x.
- Anything else: **C** (`ffmpeg-249`), the best over all measured cases without special needs. Gain over A 1.79-6.7x.

## Notes

- See the path `buffer-mapped-for-each-transfer` if the mapping of the buffer is the cost.
- See the path `new-data-while-the-device-reads-the-old` if earlier work on the device may still use the memory.
- See the path `floats-sent-as-halves` if the kernel needs only 16 bits of each number.
- If the buffer is also mapped and unmapped for each transfer, keep it mapped.
- Memory of the device that the host can write is scarce on some cards. Be ready for a failed allocation, and fall back to a staging buffer.
