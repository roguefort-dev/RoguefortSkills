# Channels to packed bytes

Problem: Write samples of several channels, one array each, as one stream of 1 to 4 bytes for each sample, lowest byte first.

Search words: interleave, pcm, planar, byte order

## Versions

- **A**: loops over channels and bytes inside the loop over the samples
- **B**: a loop for each sample size, any number of channels
- **C** `soundtouch-004`: loops with fixed counts for 1 and 2 channels of 2 and 3 bytes; the loop of B for the rest
- **D** `ffmpeg-088`: one channel after the other, each written in steps over the output
- **E** `soundtouch-004`: two channels of 2 bytes: whole words of the first channel, then the second one laid over their upper halves; the loops of C for the rest
- **F** `soundtouch-004` + `ffmpeg-170`: two channels: vectors of both are joined and one shuffle (or mask and shift) puts all bytes in place; the loops of C for the rest

## Go straight to

- shape: one channel: **C** (`soundtouch-004`). Gain over A 15-34x, B 9.2-22x, D 4.6-9.5x, E 0.99-1.06x, F 0.97-0.98x.
- shape: two channels: **F** (`soundtouch-004` + `ffmpeg-170`). Gain over A 13-23x, B 7.6-13x, C 1.11-3.8x, D 4.9-7.6x, E 1.70-4.3x.
- shape: six channels: **D** (`ffmpeg-088`). Gain over A 2.8-3.0x, B 1.42-1.51x, C 1.42-1.51x, E 1.42-1.51x, F 1.41-1.51x.
- Anything else: **F** (`soundtouch-004` + `ffmpeg-170`), the best over all measured cases without special needs. Gain over A 1.99-35x.

## Notes

- See the path `packed-samples-to-channels` for the way back.
- See the path `scale-all-channels-alike` for the opposite way, with a factor for each channel.
- See the path `sums-for-each-channel` if the samples of each channel are added up.
- The shuffle needs SSSE3, which plain x86-64 does not promise: ask the processor once.
- Upper bytes of a sample that does not fit are cut off in every version.
- For samples of 3 bytes F stores 16 bytes of which 12 count: end the vector loop early enough that nothing is written behind the output.
