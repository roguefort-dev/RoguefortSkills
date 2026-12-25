# Weights loaded in one go

Problem: A program brings many tensors of some megabytes each from the host to a graphics card before it starts.

Search words: upload, staging buffer, model loading, vulkan

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one staging buffer for one tensor: fill it, hand over the copy, wait, next tensor
- **B** `bevy-041`: one staging buffer of 16 MB: tensors are packed into it until it is full, then one submission copies them, and the host waits
- **C** `faiss-099` + `tigerbeetle-089`: a staging buffer of 16 MB in two halves: the host fills one while the device copies the other
- **D** `ncnnvk-029`: the host writes each tensor straight into its place in device memory. Not if the host cannot write into device memory.

## Go straight to

- size: any: **D** (`ncnnvk-029`). Gain over A 1.91x, B 1.83x, C 1.12x.
  - If the host cannot write into device memory: **C** (`faiss-099` + `tigerbeetle-089`). Gain over A 1.70x, B 1.63x.

## Notes

- See the path `data-sent-to-a-kernel` if new data goes to the device in every run.
- See the path `weights-larger-than-device-memory` if the weights do not all fit on the device.
- Measured with tensors of 4 MB, 128 MB in all. Smaller tensors mean more submissions and waits in A.
- Before the host writes a half again, it must wait for the copy that read this half.
- D is right only for memory that no unfinished work of the device uses. In one of a few short runs it was many times slower, so measure it on your device.
