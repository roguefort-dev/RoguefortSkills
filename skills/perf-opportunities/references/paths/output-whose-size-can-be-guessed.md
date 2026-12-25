# Output whose size can be guessed

Problem: Unpack a body block by block into memory when the size of the result is not known for sure.

Search words: size hint, realloc, decompress

## Versions

- **A**: each block goes to a buffer in between and is appended to a result that doubles when it is full
- **B** `haproxy-070`: the decoder writes into the spare room of the result, which doubles
- **C** `fasthttp-068`: the same, but a full result grows by an estimate from the share of the input that is done
- **D** `kafka-037`: the same, and the first size comes from the average ratio of earlier bodies. Not if there were no similar bodies before.
- **E** `h2o-046`: the size stands in the header and is reserved at the start, up to a limit. Not if the packed data does not say how large the result is.
- **F** `brotli-072`: a further, larger block when one is full, all joined at the end
- **G** `snappy-069`: blocks of a fixed size that are never joined. Not if the reader needs the result in one piece.

## Go straight to

- size: about 10 KB; use: speed counts: **E** (`h2o-046`). Gain over A 1.13-1.16x, B 1.14-1.29x, C 1.12-1.30x, D 1.05-1.11x, F 1.15-1.18x, G 0.99-1.04x.
  - If the packed data does not say how large the result is: **G** (`snappy-069`). Gain over A 1.10-1.13x, B 1.09-1.29x, C 1.12-1.25x, D 1.01-1.12x, F 1.12-1.17x.
    - If the reader needs the result in one piece: **A**. Gain over B 0.98-1.14x, C 0.99-1.13x, D 0.91-0.99x, F 1.02-1.03x.
- size: hundreds of KB or more; use: speed counts: **B** (`haproxy-070`). Gain over A 1.12-1.36x, C 0.77-3.6x, D 0.76-1.14x, E 0.98-1.10x, F 1.20-1.81x, G 0.97-1.08x. Slower than C in "4 MB, even ratio (for each KB of the result)" (compiled for plain x86-64), D in "4 MB, even ratio (for each KB of the result)" (compiled with AVX-512).
- use: the room taken at the end counts (fewest bytes): **F** (`brotli-072`). Gain over A 1.00-1.75x, B 1.09-1.49x, C 1.06-1.37x, D 1.12-1.82x, E 1.00-1.05x, G 1.02-6.5x.
- Anything else: **B** (`haproxy-070`), the best over all measured cases without special needs. Gain over A 0.88-1.36x. Slower than A in "10 KB, even ratio (for each KB of the result)" (compiled for plain x86-64).

## Notes

- See the path `decoded-text-of-unknown-size` if the length of the input gives an upper limit (base64).
- See the path `output-of-a-claimed-size` if the header states the size, and the output goes to a receiver that keeps it.
- Never reserve a claimed size without a limit: a hostile header can name any number.
