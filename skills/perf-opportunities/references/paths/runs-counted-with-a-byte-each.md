# Runs counted with a byte each

Problem: Each of several counters is ended by a byte of its own and reports when its run has reached a length; the reports must come in the order of their places.

Search words: regex, event queue, countdown, sorted

## Versions

- **A**: each byte is tested by all counters
- **B** `dolphin-325`: each counter searches its next event, and a heap gives the earliest one
- **C** `rocksdb-004`: each counter goes through the whole text and adds its reports to a list, which is sorted once. Not if a report must be given while the text is still read.

## Go straight to

- size: a run is ended every 40 to 1,000 bytes: **C** (`rocksdb-004`). Gain over A 2.2-20x, B 1.20-3.1x.
  - If a report must be given while the text is still read: **B** (`dolphin-325`). Gain over A 0.98-17x.
- size: a run is ended every 20,000 bytes: **B** (`dolphin-325`). Gain over A 22-25x, C 0.94-1.01x.
- Anything else: **B** (`dolphin-325`), the best over all measured cases without special needs. Gain over A 0.98-25x.

## Notes

- See the path `repeats-counted-in-one-scan` if all counters wait for the same byte.
- C keeps all reports until the end of the text, so cut long texts into pieces of some 32 KB as here, and carry the counts over.
- Not exactly the same result: within the order of reports that belong to one place.
