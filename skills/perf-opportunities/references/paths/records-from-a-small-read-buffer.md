# Records from a small read buffer

Problem: Read numbers or records of fixed size from a source through a buffer of 4 or 64 KB.

Search words: buffered read, bounds check, refill

## Versions

- **A**: a function returns the next byte; it takes a lock and tests the buffer each time
- **B**: a function returns the next byte and tests the buffer each time
- **C**: each record is copied out of the buffered reader into a variable and then taken apart
- **D** `ffmpeg-272`: before each number one test asks whether all its bytes lie in the buffer; then it is loaded at once
- **E** `ffmpeg-269`: one test for each record; then its numbers are loaded without tests
- **F** `ffmpeg-269`: one test finds how many whole records lie in the buffer; an inner loop reads them all without tests
- **G**: the whole input lies in memory, and there is no buffer. Takes more memory.

## Go straight to

- size: records of 2 bytes: **G**. Gain over A 18-85x, B 1.66-8.4x, C 11-51x, D 1.70-6.7x, E 1.35-6.8x, F 1.04-1.76x.
  - If memory is tight: **F** (`ffmpeg-269`). Gain over A 15-69x, B 1.54-6.5x, C 9.6-42x, D 1.56-5.2x, E 1.26-5.3x.
- size: records of 8 bytes: **F** (`ffmpeg-269`). Gain over A 12-13x, B 1.45-1.51x, C 1.89-2.1x, D 1.00-1.02x, E 0.99-1.01x, G 0.89-0.97x. Slower than G in "records of 8 bytes, buffer 65536, 100 MB" (compiled for plain x86-64).
- size: records of 60 bytes or more: **F** (`ffmpeg-269`). Gain over A 12-13x, B 1.44-1.51x, C 0.99-1.05x, D 1.00-1.04x, E 0.99-1.01x, G 0.87-0.97x. Slower than G in "records of 240 bytes, buffer 65536, 100 MB" (compiled for plain x86-64).
- Anything else: **F** (`ffmpeg-269`), the best over all measured cases without special needs. Gain over A 12-69x.

## Notes

- D, E and F move the bytes of a record that is cut by the end of the buffer to the front before they read on; the buffer must have room for the largest record.
- The work on a record was a short check sum. The more is done with it, the less the reader counts.
- A record that is cut by the end of the input needs an answer: the versions here leave it out.
- Bytes in memory stood for the source, and filling the buffer was a copy. Calls of the system come on top of all versions but G.
- From 8 bytes on D, E and F take about the same time, and with large records C does, too: take the simplest one then.
