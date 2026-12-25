# Records a short jump apart

Problem: Read small records from a file; between two records some bytes are skipped.

Search words: seek, buffered read, pread

## Versions

- **A**: a buffered reader that empties its buffer at each jump
- **B** `ffmpeg-241`: a jump that ends inside the buffer only moves the place in it
- **C** `zstd-034`: there is no jump: the gap is read through the buffer and thrown away
- **D**: each record is read with a call of its own at its position, without a buffer
- **E**: the whole stretch from the first to the last record is read with one call into a buffer that is kept. Not if the reader does not know beforehand how far it will go.

## Go straight to

- size: gaps of up to about 500 bytes: **E**. Gain over A 35-362x, B 1.25-3.6x, C 1.28-2.9x, D 24-113x.
  - If the reader does not know beforehand how far it will go: **C** (`zstd-034`). Gain over A 13-139x, B 0.92-1.22x, D 8.5-55x.
- size: gaps of about 5,000 bytes, buffer of 8 KB: **B** (`ffmpeg-241`). Gain over A 1.97-1.98x, C 1.19-1.23x, D 1.38x.
- size: gaps of about 5,000 bytes, buffer of 128 KB: **C** (`zstd-034`). Gain over A 12x, B 1.09-1.10x, D 4.2-4.3x.
- size: gaps of about 100,000 bytes: **D**. Gain over A 1.54-3.8x, B 1.51-2.3x.
- Anything else: **B** (`ffmpeg-241`), the best over all measured cases without special needs. Gain over A 1.02-151x.

## Notes

- See the path `small-records-written-to-a-new-file` if the small pieces are written.
- Measured on Windows with records of 30 bytes and the file in the memory of the system. A call to a remote source or a disk costs far more, which speaks for the versions with fewer calls.
- B and C are close while the gaps are small. E needs a buffer as large as the whole stretch.
