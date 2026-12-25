# Levels packed and counted

Problem: Write a list of small values with a few bits for each, and count how often each value occurs.

Search words: bit packing, argmax

## Versions

- **A**: all values are packed, then all are counted in one table
- **B** `ffmpeg-090`: 1,024 values are packed and then counted, then the next 1,024
- **C**: one loop packs and counts
- **D** `highway-073`: all are packed, then counted with counters of 16 bits in lanes
- **E** `ffmpeg-090` + `highway-073`: 1,024 values are packed and then counted in lanes, then the next

## Go straight to

- size: up to about 65,000 values: **D** (`highway-073`). Gain over A 1.44-15x, B 1.44-15x, C 1.33-13x, E 0.90-1.03x.
- size: millions of values, more than the caches hold: **E** (`ffmpeg-090` + `highway-073`). Gain over A 1.47-15x, B 1.48-15x, C 1.35-14x, D 1.01-1.51x.
- Anything else: **D** (`highway-073`), the best over all measured cases without special needs. Gain over A 1.31-15x.

## Notes

- See the path `counts-while-levels-are-written` for the ways to count.
- The size of a batch must fill whole bytes in the packed form.
- Eight values are packed at a time: a rest of fewer than eight needs a step of its own, and in C it would not be counted either.
