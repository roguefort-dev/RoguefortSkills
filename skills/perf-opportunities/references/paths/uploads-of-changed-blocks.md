# Uploads of changed blocks

Problem: In each frame some blocks of a large buffer have changed and must reach the device.

Search words: staging, dirty, compute shader, coalesce, gpu

## Versions

- **A**: one upload for each changed block
- **B** `bevy-041`: all changed blocks are packed into one new buffer and uploaded at once; users get the place of each block in it. Not if the blocks must lie at fixed places in one buffer.
- **C** `bevy-141`: as B, with a list of places; a short program on the device puts each block where it belongs. Not if the device cannot run a small program over the buffer.
- **D** `melonds-145`: one upload for each run of changed blocks
- **E** `pcsx2-273`: runs that lie at most 4 blocks apart are uploaded together
- **F** `duckstation-327`: one upload from the first to the last changed block
- **G** `dolphin-174`: everything is uploaded if anything has changed

## Go straight to

- size: a few changed blocks (fewest microseconds): **B** (`bevy-041`). Gain over A 2.1-2.9x, C 8.9-15x, D 2.1-2.9x, E 2.1-2.9x, F 33-321x, G 67-615x.
  - If the blocks must lie at fixed places in one buffer: **A**. Gain over C 4.2-5.0x, D 1.00x, E 1.00x, F 12-153x, G 23-293x.
- size: about 100 of 4,096 blocks; order: spread out (fewest microseconds): **B** (`bevy-041`). Gain over A 4.5-38x, C 1.51-6.4x, D 4.4-37x, E 4.3-33x, F 26-39x, G 26-40x.
  - If the blocks must lie at fixed places in one buffer: **C** (`bevy-141`). Gain over A 3.0-5.9x, D 2.9-5.8x, E 2.8-5.3x, F 4.0-26x, G 4.1-26x.
    - If the device cannot run a small program over the buffer: **E** (`pcsx2-273`). Gain over A 1.04-1.13x, D 1.03-1.10x, F 0.77-9.0x, G 0.79-9.2x. Slower than F in "100 of 4096 blocks of 256 bytes, spread out: time in the model" (compiled for plain x86-64), G in "100 of 4096 blocks of 256 bytes, spread out: time in the model" (compiled for plain x86-64).
- size: about 100 of 4,096 blocks; order: in runs or in one corner (fewest microseconds): **B** (`bevy-041`). Gain over A 4.5-38x, C 1.51-6.4x, D 1.20-19x, E 1.20-3.2x, F 1.62-30x, G 26-40x.
  - If the blocks must lie at fixed places in one buffer: **E** (`pcsx2-273`). Gain over A 2.4-14x, C 0.80-2.4x, D 1.00-7.2x, F 0.60-25x, G 8.3-33x. Slower than C in "100 of 4096 blocks of 4096 bytes, in one corner: time in the model" (compiled for plain x86-64), F in "100 of 4096 blocks of 256 bytes, in one corner: time in the model" (compiled for plain x86-64).
- size: about half of the blocks (fewest microseconds): **B** (`bevy-041`). Gain over A 4.7-58x, C 1.03-1.50x, D 1.12-30x, E 1.12-3.8x, F 2.0x, G 2.0x.
  - If the blocks must lie at fixed places in one buffer: **C** (`bevy-141`). Gain over A 4.5-39x, D 1.08-20x, E 1.08-2.5x, F 1.33-1.98x, G 1.35-1.98x.
    - If the device cannot run a small program over the buffer: **F** (`duckstation-327`). Gain over A 2.3-29x, D 0.55-15x, E 0.55-1.89x, G 1.00-1.01x. Slower than D in "2000 of 4096 blocks of 4096 bytes, in runs of 16: time in the model" (compiled for plain x86-64), E in "2000 of 4096 blocks of 4096 bytes, in runs of 16: time in the model" (compiled for plain x86-64).

## Notes

- See the path `uploads-that-come-in-bursts` if many large pictures arrive in one frame.
- Counted with assumed costs of a call, a byte and a pass on the device, nothing ran on a device.
- E, F and G also send blocks that have not changed: the copy in memory must hold their right content.
