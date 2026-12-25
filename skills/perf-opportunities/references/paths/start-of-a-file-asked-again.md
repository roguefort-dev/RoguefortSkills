# Start of a file asked again

Problem: Answer questions about the first 16 bytes of a file, again and again.

Search words: file header, magic, pread, seek

## Versions

- **A**: the file is opened, read and closed for each question
- **B** `dolphin-214`: the file stays open; each question goes to the start and reads. Not if the file can be replaced by another one with the same name.
- **C** `dolphin-214`: the 16 bytes are kept in memory. Not if the start of the file can change while the program runs.

## Go straight to

- size: any: **C** (`dolphin-214`). Gain over A 66692-67014x, B 4559-4604x.
  - If the start of the file can change while the program runs: **B** (`dolphin-214`). Gain over A 15x.
    - If the file can be replaced by another one with the same name: **A**.

## Notes

- See the path `facts-about-many-files` for size, time and kind of files.
- B moves the one place of the open file: only one thread may ask at a time, or the read must name its place.
- The first opening (B) and the first read (C) are not in the gains.
