# Reads a decoder will make

Problem: A decoder needs some buffers of a file that lies behind slow requests; load them.

Search words: coalesce, range request, object store, tensor

## Versions

- **A**: the whole file is loaded with one request
- **B**: the decoder asks for each buffer when it comes to it
- **C** `arrow-155`: the decoder runs once over a source that only notes the ranges; all are asked for at once
- **D** `arrow-155` + `rocksdb-140`: the same, and ranges with small gaps between them are joined to one request

## Go straight to

- shape: a few of many columns are wanted (fewest ms): **C** (`arrow-155`). Gain over A 1.15-25x, B 1.00-15x, D 1.00-16x.
- shape: all columns are wanted (fewest ms): **A**. Gain over B 1.00-164x, C 1.00-7.0x, D 1.00x.

## Notes

- See the path `pages-missing-in-a-cache` if the wanted parts are pages in a row and some of them are in a cache.
- See the path `ranges-read-from-a-remote-file` if all wanted parts are known before.
- Counted in a model with assumed costs of a request and of a byte. Choose the gap that is still read so that it costs less than one more request: about the time of a request times the speed of the line.
- C and D need a decoder whose reads do not depend on the bytes that it has read before.
