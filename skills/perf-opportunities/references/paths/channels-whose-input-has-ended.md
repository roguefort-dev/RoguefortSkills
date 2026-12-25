# Channels whose input has ended

Problem: Each channel of a mixer runs through a long effect at every block, also when its sound ended long ago.

Search words: reverb tail, partitioned convolution, silence

## Versions

- **A**: every channel is computed at every block
- **B** `csound-016`: a counter for each channel: set to the length of the response at a block with sound, one less at a block without; at zero the channel is skipped. Not if the caller does not say which blocks hold sound.
- **C** `mgba-080`: the same counter, but the samples of the block are tested for zeros
- **D** `csound-016`: the samples that are not zero are counted as they enter and leave a window as long as the response
- **E**: each past block has a mark for sound; only marked blocks are multiplied, and the mark comes from a test of the samples
- **F**: the same, and the caller says which blocks hold sound. Not if the caller does not say which blocks hold sound.

## Go straight to

- hits: sound for a tenth of the time, and the caller marks the silent blocks: **E**. Gain over A 7.4-11x, B 1.27-6.5x, C 1.28-6.9x, D 1.29-6.7x, F 0.92-1.01x.
- hits: sound for a tenth of the time, but the caller does not mark the silent blocks, which hold zeros: **E**. Gain over A 9.0-11x, B 9.2-11x, C 1.30-5.1x, D 1.31-5.0x, F 8.9-11x.
- hits: sound nearly always: **E**. Gain over A 1.06-1.17x, B 1.04-1.19x, C 1.09-1.12x, D 1.11-1.12x, F 0.97-1.02x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.06-11x.

## Notes

- See the path `weighted-sums-over-a-window-that-is-often-silent` if a few running sums follow the input and no long response does.
- Only exact zeros count as silence in C, D and E. Very small numbers that never become zero keep a channel alive: set them to zero first.
- E and F need an effect that keeps its past blocks apart, as a convolution in parts does. An effect with feedback can only use B to D, and only if its tail has an end.
