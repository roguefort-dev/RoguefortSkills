# Area inside an earlier one

Problem: Answer requests for ranges of computed items, where a request often lies partly or wholly in ranges that were already computed.

Search words: interval

## Versions

- **A**: a cache that is asked for exactly the same range
- **B** `libvips-077`: the same cache, but the largest ranges are computed first. Not if the requests must be served in the order in which they come.
- **C** `libvips-022`: a request also takes its items from an earlier range that encloses it
- **D** `libvips-022` + `libvips-077`: the same, and the largest ranges are computed first. Not if the requests must be served in the order in which they come.
- **E** `ffmpeg-057`: an ordered map of parts that do not overlap; only the missing parts are computed

## Go straight to

- shape: each range begins where an earlier one ended: **D** (`libvips-022` + `libvips-077`). Gain over A 2.3-3.0x, B 2.3-2.9x, C 2.3-2.9x, E 1.05-1.45x.
  - If the requests must be served in the order in which they come: **E** (`ffmpeg-057`). Gain over A 1.84-2.8x, C 1.86-2.8x.
- shape: the ranges overlap by more than half: **E** (`ffmpeg-057`). Gain over A 3.8-8.6x, B 3.8-8.6x, C 3.8-8.6x, D 1.42-2.9x.
- Anything else: **E** (`ffmpeg-057`), the best over all measured cases without special needs. Gain over A 1.84-8.6x.

## Notes

- E answers with several parts instead of one piece: the reader must go over them, or you copy them together.
- The items must depend only on their place, not on the range in which they were computed.
