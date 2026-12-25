# Broken transfer of a large file

Problem: A long transfer breaks before its end and must be finished.

Search words: resume, retry, checkpoint, range request

## Versions

- **A**: the transfer starts again from the first byte
- **B** `redis-167`: the bytes that came are kept, and the rest is asked for from there. Not if the server cannot send a part of a file.

## Go straight to

- size: any: **B** (`redis-167`). Gain over A 1.58x.
  - If the server cannot send a part of a file: **A**.

## Notes

- See the path `one-small-file-of-a-remote-archive` if only a small part of the file is needed.
- Send the tag of the file along, so that the server starts anew if the file has changed since.
- Nothing was timed: 30 ms for each round trip and 20 MB/s are assumed, and each try of A came 7 MB further than the one before. If every try breaks at the same place, A never ends.
