# Literals and copies decoded

Problem: Decode a compressed block that consists of literals and of copies from the output (Snappy), safe against damaged input.

Search words: decompress, bounds check, lz77, overlapping copy

## Versions

- **A**: every check for each item; input and output position are fields of an object
- **B** `dolphin-163`: the positions are kept in local variables
- **C** `dolphin-163` + `ffmpeg-269`: one check that input and output have room for the largest item; rare items are handled inside the loop
- **D** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001`: rare items leave the fast loop for the careful code
- **E** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052`: as D, with the fast loop in a function of its own
- **F** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100`: as E; positions are compared with limits that were moved in advance
- **G** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `lz4-039`: as E; both limits become one count of safe rounds
- **H** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100` + `sqlite-103`: as F; one table entry for length and distance, in which rare items fail the usual test
- **I** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100` + `sqlite-103` + `lz4-029`: as H; a conditional move chooses between literal and copy
- **J** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100` + `sqlite-103` + `lz4-029` + `snappy-028`: as I, two items for each check
- **K** `dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100` + `sqlite-103` + `lz4-029` + `snappy-028` + `snappy-041`: as J, each copy carried out one item later

## Go straight to

- size: blocks of about 64 KB; shape: text, records or a mixture: **H** (`dolphin-163` + `ffmpeg-269` + `jpegturbo-001` + `libdeflate-052` + `haproxy-100` + `sqlite-103`). Gain over A 2.4-3.0x, B 2.4-3.0x, C 1.19-1.48x, D 1.27-1.48x, E 1.27-1.48x, F 1.23-1.49x, G 1.31-1.48x, I 1.01-1.10x, J 0.98-1.09x, K 1.03-1.14x.
- size: blocks of about 1 KB; shape: text, records or a mixture: **C** (`dolphin-163` + `ffmpeg-269`). Gain over A 1.21-2.0x, B 1.20-2.0x, D 0.95-1.04x, E 1.04-1.12x, F 1.01-1.14x, G 1.09-1.25x, H 0.93-1.20x, I 1.08-1.43x, J 1.15-1.59x, K 1.19-1.84x.
- shape: data that hardly compresses, long runs or short periods: **C** (`dolphin-163` + `ffmpeg-269`). Gain over A 0.90-3.9x, B 0.89-3.9x, D 0.96-1.09x, E 0.97-1.14x, F 1.00-1.09x, G 1.00-1.09x, H 0.99-1.05x, I 0.99-1.11x, J 0.92-1.10x, K 1.01-1.24x. Slower than B in "short periods, blocks of 64 KB, ns per KB" (compiled for plain x86-64).
- Anything else: **C** (`dolphin-163` + `ffmpeg-269`), the best over all measured cases without special needs. Gain over A 0.90-3.9x.

## Notes

- See the path `is-compressed-data-valid` if the output is not wanted, only whether the data are sound.
- See the path `short-appends-with-several-tests` if only the order of the tests before one short copy is open.
- The fast loop writes more than an item needs, but only inside the output buffer; the last items must go through the careful code.
- All versions refuse the same damaged blocks, but what they have written until then can differ.
