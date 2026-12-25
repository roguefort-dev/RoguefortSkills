# Residuals into a bit stream

Problem: Write small differences into a bit stream, each as a code for its size followed by its low bits, highest bit first.

Search words: huffman, bit writer, jpeg, variable-length code, magnitude

## Versions

- **A**: two writes for each value, and the writer stores byte by byte
- **B** `ffmpeg-067`: the code of each size is stored shifted, so that code and low bits are joined and written once; byte by byte
- **C** `zlibng-058`: two writes, and the writer stores a whole word each time and moves on by the full bytes
- **D** `jpegturbo-076` + `ffmpeg-260`: two writes, and the writer stores a word only when it is full
- **E** `ffmpeg-067` + `zlibng-058`: one write with the shifted code, a whole word stored each time
- **F** `ffmpeg-067` + `ffmpeg-260`: one write with the shifted code, a word stored only when it is full
- **G** `zlibng-059` + `zlibng-058`: two values are joined before each write, a whole word stored each time
- **H** `ffmpeg-067` + `zlibng-058`: a table holds the finished bits of each value, a whole word stored each time. Not if there is no room for a table with an entry for each possible value.
- **I** `ffmpeg-067` + `ffmpeg-260`: a table holds the finished bits of each value, a word stored only when it is full. Not if there is no room for a table with an entry for each possible value.
- **J** `libjxl-060` + `zlibng-058`: eight values at a time: code and low bits are joined in lanes, then neighbours; a whole word stored for each group. Needs AVX2.
- **K** `libjxl-060` + `ffmpeg-260`: the same, a word stored only when it is full. Needs AVX2.

## Go straight to

- size: values of 8 bits: **J** (`libjxl-060` + `zlibng-058`). Gain over A 2.9-16x, B 3.1-7.9x, C 3.7-11x, D 2.6-12x, E 3.5-4.2x, F 2.4-3.4x, G 3.0-3.5x, H 2.3-2.7x, I 1.47-2.4x, K 1.29-1.91x.
  - On a processor without AVX2: **I** (`ffmpeg-067` + `ffmpeg-260`). Gain over A 1.73-6.4x, B 2.1-3.4x, C 2.3-5.0x, D 1.81-5.1x, E 1.68-2.5x, F 1.43-1.60x, G 1.47-2.1x, H 1.11-1.60x.
    - If there is no room for a table with an entry for each possible value: **F** (`ffmpeg-067` + `ffmpeg-260`). Gain over A 1.09-4.3x, B 1.32-2.3x, C 1.48-3.4x, D 1.14-3.5x, E 1.18-1.54x, G 1.03-1.31x.
- size: values of 12 bits: **J** (`libjxl-060` + `zlibng-058`). Gain over A 7.1-8.7x, B 4.4-5.3x, C 3.3-6.8x, D 2.7-7.0x, E 2.1-2.5x, F 1.88-2.2x, G 1.83-2.2x, H 1.45-1.68x, I 1.32-1.53x, K 1.34-1.51x.
  - On a processor without AVX2: **I** (`ffmpeg-067` + `ffmpeg-260`). Gain over A 4.7-5.9x, B 3.2-3.4x, C 2.4-5.0x, D 1.89-5.1x, E 1.60-1.84x, F 1.42-1.49x, G 1.41-1.58x, H 1.06-1.23x.
    - If there is no room for a table with an entry for each possible value: **F** (`ffmpeg-067` + `ffmpeg-260`). Gain over A 3.3-3.9x, B 2.2-2.4x, C 1.72-3.3x, D 1.33-3.4x, E 1.12-1.23x, G 0.97-1.08x.
- Anything else: **F** (`ffmpeg-067` + `ffmpeg-260`), the best over all measured cases without special needs. Gain over A 1.09-4.9x.

## Notes

- See the path `codes-of-zeros-and-low-bits-written` if a code also counts the zeros before a value.
- See the path `stream-behind-a-partial-byte` if whole bytes are appended behind a partly used one.
- The versions with whole words write up to 8 bytes behind the end of the stream, so leave room there.
- Storing a word each time takes at most 56 new bits for a write. Codes had up to 6 bits here; longer ones allow fewer values for each write.
- The lanes take the codes from a table of 16 bytes, so no code can be longer than 8 bits there.
- The differences are numbers without a sign here. Turn the sign into the lowest bit before.
