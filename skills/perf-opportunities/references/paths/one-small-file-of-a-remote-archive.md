# One small file of a remote archive

Problem: A program needs one small file out of an archive that lies on a server; the directory of the archive stands at its end.

Search words: zip, range request, http, central directory, partial read

## Versions

- **A**: the whole archive is fetched
- **B**: the size is asked for first, then the last 16 KB, then the file. Not if the server cannot send a part of a file.
- **C** `polars-112`: the last 16 KB are asked for by a request that counts from the end; then the file. Not if the server cannot send a part of a file.
- **D** `polars-112`: the same with the last 128 KB. Not if the server cannot send a part of a file.
- **E** `velox-154`: the last 1 MB is asked for, which is the whole archive if it is small. Not if the server cannot send a part of a file.
- **F** `aeron-024` + `kafka-023`: the archive is read from the front, and the connection is closed once the file has come
- **G** `rocksdb-046`: the server keeps the small file beside the archive, and only this one is fetched. Not if the server does not offer the small file beside the archive.

## Go straight to

- size: about 30 KB: **A**. Gain over B 2.1-2.2x, C 1.09-1.28x, D 1.00x, E 1.00x, F 0.98-0.99x, G 0.97x.
- size: a megabyte or more; order: the file stands near the front: **F** (`aeron-024` + `kafka-023`). Gain over A 2.6-34x, B 3.0-4.0x, C 1.98-3.0x, D 2.2x, E 2.6-3.7x, G 0.98x.
- size: a megabyte or more; order: the file stands in the middle or near the end, or nobody knows: **G** (`rocksdb-046`). Gain over A 2.6-34x, B 2.4-4.1x, C 1.42-3.1x, D 1.21-2.2x, E 2.6-3.7x, F 1.81-34x.
  - If the server does not offer the small file beside the archive: **D** (`polars-112`). Gain over A 1.19-28x, B 1.36-3.4x, C 0.91-2.5x, E 1.19-2.3x, F 0.82-28x. Slower than F in "1 MB, file in the middle: time".
    - If the server cannot send a part of a file: **F** (`aeron-024` + `kafka-023`). Gain over A 1.00-1.96x.
- Anything else: **F** (`aeron-024` + `kafka-023`), the best over all measured cases without special needs. Gain over A 1.00-34x.

## Notes

- See the path `broken-transfer-of-a-large-file` if a long transfer can break.
- See the path `parts-of-a-remote-file-with-an-index` if several parts of a file with an index at its end are wanted.
- Nothing was timed: the times are worked out from an assumed 30 ms for each round trip and 20 MB/s, over a connection that is open already.
- F must close the connection in the middle of an answer, so the next request needs a new one.
- If the directory is longer than the part that was fetched, B to E ask once more.
- Asking for the small file costs one round trip more if the server does not have it.
