# Results read by the host

Problem: A kernel writes a result, and the host needs it in an ordinary array of its own.

Search words: readback, download, host cached, staging, pcie

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the kernel writes into device memory that the host has mapped, and the host copies from there with an ordinary copy
- **B** `mesa-178`: the same, but the host copies with streaming loads (MOVNTDQA)
- **C**: the kernel writes into device memory, and the device copies the result into host memory that is not cached
- **D** `ffmpeg-249` + `pcsx2-227`: the same, but into host memory of the cached kind
- **E** `ffmpeg-249` + `pcsx2-227`: as D, but the kernel writes into the device memory that the host could see too
- **F** `ffmpeg-249` + `pcsx2-227`: as D, but the copy runs on the transfer queue, which waits for the kernel
- **G** `pcsx2-227`: the kernel writes straight into cached host memory. Not if the kernel reads its result again or writes a place more than once.

## Go straight to

- size: any: **G** (`pcsx2-227`). Gain over A 1.37-46x, B 2.4-15x, C 7.2-42x, D 1.04-1.23x, E 1.03x, F 1.07-1.98x.
  - If the kernel reads its result again or writes a place more than once: **D** (`ffmpeg-249` + `pcsx2-227`). Gain over A 1.30-37x, B 1.97-15x, C 5.8-40x, E 0.99x, F 1.03-1.88x.

## Notes

- See the path `data-read-back-from-uncached-memory` if only the copy by the processor is the question.
- See the path `halves-read-back-as-floats` if the result has 16-bit floats and the host needs 32 bits.
- See the path `data-sent-to-a-kernel` if the data go from the host to the device.
- See the path `results-of-several-channels-read-by-the-host` if there are several results at once.
- The host asked for the end of the work without sleeping. A was timed only up to 64 KB, because it is so slow.
