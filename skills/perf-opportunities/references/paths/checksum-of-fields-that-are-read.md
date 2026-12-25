# Checksum of fields that are read

Problem: A parser takes fields of different widths out of a frame, and the 16-bit CRC of the frame is needed at its end.

Search words: one pass

## Versions

- **A**: each byte updates the checksum while it is read
- **B**: each field updates the checksum after it was read, one byte for each step
- **C**: the checksum follows whenever 8 bytes were used up
- **D** `flac-053`: the start of the frame is kept, and all consumed bytes go through the checksum in one call at the end, one byte for each step
- **E** `flac-053` + `ffmpeg-111`: one call at the end with eight tables
- **F** `flac-053` + `dragonfly-052`: one call at the end, 8 bytes for each step with shifts and XOR
- **G** `flac-053` + `ffmpeg-179`: one call at the end with carry-less products. Not without carry-less multiplication (PCLMULQDQ).
- **H** `abseil-097` + `ffmpeg-111`: the checksum is made in the loop that copies the bytes into the buffer, with eight tables. Not if the code that fills the buffer cannot be changed or does not know where a frame ends.

## Go straight to

- size: frames in the caches: **G** (`flac-053` + `ffmpeg-179`). Gain over A 2.9-3.7x, B 2.5-3.4x, C 1.44-2.9x, D 2.5-3.5x, E 1.18-1.55x, F 1.33-1.70x, H 1.18-1.49x.
  - Without carry-less multiplication (PCLMULQDQ): **E** (`flac-053` + `ffmpeg-111`). Gain over A 2.4-2.5x, B 2.1-2.3x, C 1.21-1.85x, D 2.1-2.3x, F 1.10-1.15x, H 0.96-1.00x.
- size: a long file that comes from memory: **G** (`flac-053` + `ffmpeg-179`). Gain over A 1.47-1.49x, B 1.33-1.37x, C 1.11-1.16x, D 1.82-1.86x, E 1.19x, F 1.26-1.27x, H 1.17-1.19x.
  - Without carry-less multiplication (PCLMULQDQ): **C**. Gain over A 1.28-1.33x, B 1.14-1.23x, D 1.60-1.64x, E 1.03-1.07x, F 1.09-1.13x, H 1.03-1.05x.
- Anything else: **E** (`flac-053` + `ffmpeg-111`), the best over all measured cases without special needs. Gain over A 1.24-2.5x.

## Notes

- See the path `crc16-of-a-key` for the choice of the CRC routine itself (measured there with another polynomial).
- See the path `checksum-of-more-bytes` if the bytes lie in one block and a CRC-32 is wanted.
- See the path `crc64-of-a-large-value` for a CRC of 64 bits.
- The shifts of F fit one polynomial only; another one needs other shifts.
