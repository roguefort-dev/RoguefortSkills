# List packed before its upload

Problem: The host sends a list of 32-bit floats to a kernel that reads vectors of four, and the length is no multiple of four.

Search words: staging, memcpy, padding, vec4

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the numbers are copied into an array of vectors on the host first, then this array is sent
- **B** `ffmpeg-180`: the list is sent as it is; only the buffer on the device is rounded up to full vectors. Not if the buffer on the device ends with the last number.

## Go straight to

- size: any: **B** (`ffmpeg-180`). Gain over A 3.2-4.4x.
  - If the buffer on the device ends with the last number: **A**.

## Notes

- See the path `last-numbers-of-a-list` if the question is how the kernel handles the end.
- See the path `data-sent-to-a-kernel` if the question is which memory the list goes through.
- The numbers behind the end are whatever the buffer held. If the kernel uses them, as a sum does, write a neutral value there.
