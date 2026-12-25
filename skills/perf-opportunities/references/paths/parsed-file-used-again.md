# Parsed file used again

Problem: A small text file is needed in parsed form again and again, and it seldom changes.

Search words: mtime, stat, config, content hash

## Versions

- **A**: the file is read and parsed each time
- **B** `nginx-076`: the parsed form is kept with time and size of the file; both are compared first, and only a changed file is parsed again. Not if the file can change without another time or size.

## Go straight to

- size: files of a few KB: **B** (`nginx-076`). Gain over A 2.2-2.3x.
  - If the file can change without another time or size: **A**.

## Notes

- See the path `open-file-cache` if only the open file and its size are needed.
- Times of files are coarse: if the change is about as recent as one step of that clock, parse again.
