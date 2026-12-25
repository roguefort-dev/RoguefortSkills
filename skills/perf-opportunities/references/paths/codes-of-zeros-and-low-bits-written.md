# Codes of zeros and low bits written

Problem: Write numbers as a run of zeros, a one and k low bits (Rice codes), highest bit first.

Search words: golomb, unary, bit writer, entropy

## Versions

- **A**: a call of the bit writer for each zero, one for the "one", one for the low bits; a word of 32 bits, fields that cross it are split
- **B**: the zeros in one call, then two more calls
- **C** `x264-096`: "one" and low bits as one number, written with the width of the whole code
- **D** `x264-096` + `meshopt-086`: the same, and room for the whole block is made once
- **E** `x264-096` + `ffmpeg-260`: bits are collected in 64 bits, and words of 32 are stored
- **F** `x264-096` + `ffmpeg-260` + `meshopt-086`: the same, and room for the whole block is made once
- **G** `x264-096` + `zlibng-058` + `meshopt-086`: the 64-bit word is stored after each code, and the place moves on by its whole bytes; room made once
- **H** `x264-096` + `ffmpeg-260` + `meshopt-086`: only full words of 64 bits are stored; room made once
- **I** `x264-096` + `zlibng-059` + `zlibng-058` + `meshopt-086`: two codes are joined in a register if both are short enough, then stored as in G

## Go straight to

- size: any:
  - Compiled for plain x86-64: **H** (`x264-096` + `ffmpeg-260` + `meshopt-086`). Gain over A 6.0-7.1x, B 4.4-5.3x, C 1.11-1.41x, D 1.18-1.32x, E 1.64-1.96x, F 1.72-1.88x, G 1.38-1.74x, I 0.96-1.10x.
  - Compiled with AVX-512 allowed: **I** (`x264-096` + `zlibng-059` + `zlibng-058` + `meshopt-086`). Gain over A 6.0-6.7x, B 4.8-5.1x, C 1.07-1.22x, D 1.16-1.32x, E 1.75-1.95x, F 1.71-1.85x, G 1.57-1.76x, H 1.02-1.36x.

## Notes

- See the path `bits-added-to-a-buffer-in-place` if the fields are plain, without a code, and the buffer is used again for each message.
- See the path `codes-of-zeros-and-low-bits-read` if the codes are read.
- Room made once must hold the longest code: a value far above 2^k has a long run of zeros. Such a code asks for more room. Here it was 8 bytes for each number, far more than most codes take.
- G and I store 8 bytes at each step, so there must be 8 spare bytes behind the last code.
