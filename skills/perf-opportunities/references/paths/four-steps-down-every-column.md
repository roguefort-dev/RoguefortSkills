# Four steps down every column

Problem: Run four steps down all columns of a picture of floats, each adding a weighted sum of the upper and lower neighbour, as in a wavelet transform.

Search words: lifting, dwt

## Versions

- **A**: each column is copied into a line, worked on and written back
- **B** `ffmpeg-290`: 16 columns are packed into a small buffer; each step runs over its rows
- **C** `ffmpeg-290`: the same buffer, with all four steps in one wave from top to bottom
- **D** `flycast-078`: strips of 32 columns in the picture itself, step after step
- **E**: whole rows of the picture, step after step
- **F**: whole rows of the picture, all four steps in one wave: each step follows a row or two behind the one before

## Go straight to

- size: 64 x 64 floats: **E**. Gain over A 6.3-8.2x, B 1.25-1.36x, C 1.21-1.27x, D 1.24-1.33x, F 1.19-1.52x.
- size: 512 x 512 floats or more: **F**. Gain over A 5.9-51x, B 1.24-3.6x, C 1.35-3.3x, D 1.55-6.7x, E 1.01-1.91x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 5.3-51x.

## Notes

- See the path `filter-columns-with-borders` if each output is one weighted sum of several rows.
- The rows must be computed in lanes in every version; a loop in which the compiler cannot rule out that the three rows overlap may stay scalar.
- Rows of up to 4,096 floats were measured. The wave keeps about six rows in the cache.
