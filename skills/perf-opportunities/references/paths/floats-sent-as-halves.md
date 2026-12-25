# Floats sent as halves

Problem: The host has 32-bit floats, and a kernel needs them as 16-bit floats in device memory.

Search words: fp16, half precision, upload, f16c

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the 32-bit floats go to a staging buffer, are copied to the device and converted there
- **B** `duckstation-008`: a kernel reads the 32-bit floats from host memory and writes 16-bit ones to device memory
- **C** `duckstation-008`: the host writes 32-bit floats straight into device memory, a kernel converts them. Not if the host cannot write to device memory.
- **D** `ncnnvk-028`: one thread of the host converts into a staging buffer, and the device copies it
- **E** `ncnnvk-028`: the same with eight threads. Needs several free threads.
- **F** `ncnnvk-028` + `ncnnvk-029`: the host converts and writes the 16-bit floats straight into device memory. Not if the host cannot write to device memory. Needs several free threads.

## Go straight to

- size: any: **F** (`ncnnvk-028` + `ncnnvk-029`). Gain over A 2.9x, B 2.8x, C 1.93x, D 1.28-1.72x, E 1.65x.
  - If the host cannot write to device memory: **D** (`ncnnvk-028`). Gain over A 1.66-2.3x, B 1.63-2.2x, E 0.96x.

## Notes

- See the path `halves-read-back-as-floats` if the numbers go from the device to the host.
- See the path `data-sent-to-a-kernel` if the numbers keep their width.
- The host converts with the F16C instructions.
- Not exactly the same result: within the last bit: the device may round in another way than the processor.
