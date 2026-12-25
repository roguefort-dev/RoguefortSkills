# Short appends with several tests

Problem: A decoder of a packed stream (as in Snappy) appends short runs and copies to its output; several conditions decide whether it may copy a fixed 16 bytes.

Search words: decompress, lz77, wild copy, literal, slop

## Versions

- **A**: long runs are asked for first, then room in the output, bytes in the input and the length of the run
- **B** `lz4-032`: the length of the run is tested before room and input
- **C** `lz4-032` + `lz4-030`: the fast way with all its tests comes before every other question, so that long runs are asked for only behind it
- **D** `lz4-032` + `lz4-030` + `ffmpeg-269`: one test asks at once for the 16 bytes of the copy and the 5 bytes of the next tag
- **E** `lz4-032` + `lz4-030` + `ffmpeg-269` + `snappy-027`: runs that are split over two pieces of input are copied directly, without a try at the fast way
- **F** `lz4-032` + `lz4-030` + `ffmpeg-269` + `snappy-027`: the test for the end of the input is repeated at the end of each branch

## Go straight to

- size: any: **A**. Gain over B 0.99-1.03x, C 0.98-1.04x, D 0.90-1.04x, E 0.90-1.05x, F 0.99-1.10x. Slower than D in "half short runs, half copies, pieces of about 4096 bytes, ns per item" (compiled with AVX-512), E in "half short runs, half copies, pieces of about 4096 bytes, ns per item" (compiled with AVX-512).

## Notes

- See the path `fields-of-a-tag-byte` if the time goes into the fields of the tag.
- See the path `literals-and-copies-decoded` if the whole loop of the decoder can change.
- The order of the tests decides little here. D and E were about a tenth faster than A when half of the items are short runs and the input comes in pieces of 300 bytes or more, a few hundredths in most other cases, and slower than A with pieces of about 30 bytes. F was slower than E everywhere.
- The copy of 16 bytes needs 16 bytes of room in the output and 16 readable bytes in the input. The tests for both must stay.
