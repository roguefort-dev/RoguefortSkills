# Bodies that may not shrink

Problem: A server packs response bodies before it sends them, and some of them (pictures, packed files) do not get smaller.

Search words: gzip, compress, content type, incompressible, deflate

## Versions

- **A**: every body is packed; the result is thrown away if it is longer
- **B** `h2o-144`: bodies below a least size and those with the label of a packed type are sent whole
- **C** `zstd-021`: every body is packed as in A, but the packer takes larger steps the longer it finds nothing
- **D** `h2o-144` + `pebble-110`: the same as B, and for bodies without a label a running mean of the gain says whether to pack; one of eight is always packed to keep the mean up to date. Not if no body that would shrink may be sent whole.
- **E** `h2o-144` + `zstd-022`: the same as B, and for bodies without a label the first few KB are packed on trial. Not if no body that would shrink may be sent whole.
- **F** `h2o-144` + `zstd-022` + `zstd-021`: trial and larger steps together. Not if no body that would shrink may be sent whole.

## Go straight to

- hits: most bodies are text: **B** (`h2o-144`). Gain over A 1.15x, C 1.01-1.02x, D 1.00x, E 1.00x, F 1.00x.
- hits: most bodies are packed already; use: each body has a label: **B** (`h2o-144`). Gain over A 8.8-9.0x, C 1.43-1.45x, D 0.98-0.99x, E 1.00x, F 0.99x.
- hits: half of the bodies are packed already; use: no label: **D** (`h2o-144` + `pebble-110`). Gain over A 2.4-2.5x, B 2.4-2.5x, C 1.35-1.37x, E 1.49-1.51x, F 1.33-1.34x.
  - If no body that would shrink may be sent whole: **C** (`zstd-021`). Gain over A 1.78-1.82x, B 1.79-1.82x.
- hits: only the head of a body shrinks; use: no label: **C** (`zstd-021`). Gain over A 6.2-6.3x, B 6.2-6.3x, D 0.91-0.94x, E 6.3-6.5x, F 1.16-1.17x.
- hits: a packed head with much text behind it; use: no label, few bytes shall be sent (lowest share): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.77x, F 1.77x.
- Anything else: **C** (`zstd-021`), the best over all measured cases without special needs. Gain over A 1.13-6.3x.

## Notes

- The trial of E and F looks at the head only: a body with a packed head and text behind it is sent whole, and all the gain is lost.
- D sends some bodies whole that would shrink, if they come between many that do not.
- Not exactly the same result: within the bytes that are sent: every version gives the same body after unpacking.
