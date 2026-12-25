# Halves read back as floats

Problem: A kernel leaves 16-bit floats in device memory, and the host needs them as 32-bit floats.

Search words: fp16, half precision, readback, f16c

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the device converts to 32 bits in its own memory, then the result is copied to the host
- **B**: a kernel converts and writes the 32-bit floats straight into host memory
- **C** `ncnnvk-028`: the device copies the 16-bit floats to host memory, and one thread converts them
- **D** `ncnnvk-028`: the same with eight threads. Needs several free threads.

## Go straight to

- size: any: **C** (`ncnnvk-028`). Gain over A 1.31-1.55x, B 1.29-1.51x, D 0.91-2.3x.

## Notes

- See the path `floats-sent-as-halves` if the numbers go from the host to the device.
- The host converts with the F16C instructions.
