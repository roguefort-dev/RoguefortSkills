# Parts of a remote file with an index

Problem: Open a file in a slow remote store whose index stands at its end, and read some or all of its parts.

Search words: footer, range request, parquet, object store

## Versions

- **A**: requests one after the other for the size, the last 16 bytes and the index; then one for each part
- **B**: the size is asked for, then the last 64 KB; then one request for each part
- **C** `polars-112`: the last 64 KB are asked for with a request that counts from the end; then one request for each part. Not if the server cannot send the last bytes of a file whose size is not known.
- **D** `velox-154`: the size is asked for; a file of up to 8 MB is fetched whole, of a larger one the last 64 KB and then each part
- **E** `velox-154`: a file of up to 8 MB, whose size is known, is fetched whole with the first request; of a larger one the last 64 KB and then each part. Not if the size of the file is not known from a listing.

## Go straight to

- size: files up to 2 MB of which all is wanted; use: about 30 ms to the first byte: **E** (`velox-154`). Gain over A 3.7-4.9x, B 1.99-3.6x, C 1.00-2.7x, D 1.60-1.99x.
  - If the size of the file is not known from a listing: **D** (`velox-154`). Gain over A 2.3-2.5x, B 1.00-1.92x, C 0.50-1.54x. Slower than C in "file opened: file of 40 KB, all of it, 30 ms to the first byte: time in the model".
- size: files of 5 MB or more, a part of them wanted; use: about 30 ms to the first byte: **C** (`polars-112`). Gain over A 1.10-1.98x, B 1.10-1.49x, D 1.10-1.81x, E 1.00-1.31x.
  - If the server cannot send the last bytes of a file whose size is not known: **E** (`velox-154`). Gain over A 1.10-1.54x, B 1.10-1.27x, D 1.10-1.38x.
    - If the size of the file is not known from a listing: **B**. Gain over A 1.00-1.32x, D 1.00-1.21x.
- size: any; use: about 1 ms to the first byte: **C** (`polars-112`). Gain over A 1.01-3.6x, B 1.01-1.71x, D 1.01-18x, E 1.00-18x.
  - If the server cannot send the last bytes of a file whose size is not known: **B**. Gain over A 1.00-2.1x, D 1.00-13x, E 0.58-13x. Slower than E in "file opened: file of 40 KB, all of it, 1 ms to the first byte: time in the model".
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-2.5x.

## Notes

- See the path `ranges-read-from-a-remote-file` if the places of the parts are known.
- See the path `one-small-file-of-a-remote-archive` if one small file of an archive is wanted.
- Nothing was timed: the times are worked out. Assumed: a request waits 30 ms, or 1 ms, for its first byte and then gets 100 MB in a second; 8 requests run at once.
- Some servers ignore a request that counts from the end and send the whole file: look at the status of the answer. A listed size may be out of date: compare the length of the answer.
