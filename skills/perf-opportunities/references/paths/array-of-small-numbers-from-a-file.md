# Array of small numbers from a file

Problem: Read an array of 16-bit numbers, most of them small, from a file.

Search words: deserialize, varint, bulk read, byte order

## Versions

- **A**: two bytes at a time are read from a buffered stream and joined
- **B** `ffmpeg-272`: blocks of 8 KB are read and converted in a loop
- **C** `mesen2-033`: the memory of the whole array is filled by one read
- **D** `redis-065`: the file holds small numbers in one byte; they are read byte after byte from the stream. Not if the format of the file is given.
- **E** `redis-065`: the same form, but the file is read as a whole first. Not if the format of the file is given.
- **F** `redis-065` + `scylladb-107`: the same, with one wide load for each number. Not if the format of the file is given.
- **G** `redis-065` + `scylladb-107`: the same, and 8 numbers at once if no flag is set. Not if the format of the file is given.

## Go straight to

- size: any: **C** (`mesen2-033`). Gain over A 3.9-18x, B 1.22-2.8x, D 3.9-48x, E 1.98-13x, F 2.8-9.9x, G 1.49-10x.

## Notes

- See the path `small-numbers-in-seven-bit-groups` if the short form is to be written.
- C is right only if the file has the byte order of the processor; else swap the bytes afterwards.
- The file was in the cache of the system. On a slow disk or a network the short form can win, because it has fewer bytes if most numbers are small.
- B as measured never ends if the file is shorter than the array: test for a read of zero bytes.
- F and G read whole words of 4 and 8 bytes: leave 8 bytes free behind the text.
- None of D to G tests for a damaged file, such as a number of more than three bytes.
