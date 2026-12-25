# List of parts of a growing recording

Problem: Keep a file with the list of all parts of a recording that is written part by part.

Search words: manifest, playlist

## Versions

- **A**: after each part the whole list is written into a new file that takes the place of the old one
- **B** `ffmpeg-237`: the lines are collected in memory and written once at the end. Not if somebody reads the list while the recording runs, or it must still be there after a crash.
- **C** `dolphin-269`: the whole list is written after each group of 50 parts and at the end. Not if somebody reads the list while the recording runs, or it must still be there after a crash.
- **D**: the file stays open, and one line is added for each part. Not if the list needs an end mark, or a reader must never see half a line.

## Go straight to

- size: any: **B** (`ffmpeg-237`). Gain over A 18-726x, C 1.00-15x, D 0.58-9.6x. Slower than D in "20 parts (ns)" (compiled with AVX-512).
  - If somebody reads the list while the recording runs, or it must still be there after a crash: **D**. Gain over A 6.5-79x.
    - If the list needs an end mark, or a reader must never see half a line: **A**.
- use: the bytes written count (fewest bytes written per part): **B** (`ffmpeg-237`). Gain over A 11-500x, C 1.00-11x, D 1.00x.
  - If somebody reads the list while the recording runs, or it must still be there after a crash: **D**. Gain over A 11-500x.
    - If the list needs an end mark, or a reader must never see half a line: **A**.

## Notes

- With C up to 49 parts are missing from the list while the recording runs.
- Nothing was forced to the disk. Real small files on Windows (NTFS).
- For 20 parts the two builds disagree which of B and D is ahead, though both do the same calls of the system. Only the distance to A is sure there.
- Not exactly the same result: within what a reader sees during the recording; at its end the lists are equal.
