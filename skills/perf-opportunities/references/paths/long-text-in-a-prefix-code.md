# Long text in a prefix code

Problem: Decode a text in a prefix code (Huffman code) with codes of up to 11 bits.

Search words: bit reader, entropy, inflate

## Versions

- **A**: a refill of the bit buffer and one table lookup for each symbol
- **B** `ffmpeg-259`: one refill for five symbols, because five codes surely fit into it
- **C** `ffmpeg-267` + `ffmpeg-259`: the same, but the code of the most frequent symbol is tested before the table is asked
- **D** `ffmpeg-268` + `ffmpeg-259`: an entry of the table holds up to four complete symbols; one refill for five lookups
- **E** `zstd-113` + `ffmpeg-259`: the text is coded as four streams, and one symbol from each is decoded in turn. Not if the form of the coded text is given and has one stream only.

## Go straight to

- shape: letters of different frequency, as in a text: **E** (`zstd-113` + `ffmpeg-259`). Gain over A 4.6-5.9x, B 2.9-3.7x, C 4.4-5.4x, D 2.5-2.6x.
  - If the form of the coded text is given and has one stream only: **D** (`ffmpeg-268` + `ffmpeg-259`). Gain over A 1.85-2.3x, B 1.16-1.43x, C 1.74-2.1x.
- shape: one symbol makes up nine tenths of the text: **E** (`zstd-113` + `ffmpeg-259`). Gain over A 4.7-6.0x, B 2.9-3.7x, C 2.1-2.4x, D 1.13-1.28x.
  - If the form of the coded text is given and has one stream only: **D** (`ffmpeg-268` + `ffmpeg-259`). Gain over A 3.7-5.2x, B 2.3-3.3x, C 1.66-2.1x.
- shape: all symbols alike: **E** (`zstd-113` + `ffmpeg-259`). Gain over A 4.7-5.9x, B 2.9-3.7x, C 3.5-4.4x, D 3.4-4.1x.
  - If the form of the coded text is given and has one stream only: **B** (`ffmpeg-259`). Gain over A 1.59-1.61x, C 1.16-1.21x, D 1.06-1.40x.
- Anything else: **D** (`ffmpeg-268` + `ffmpeg-259`), the best over all measured cases without special needs. Gain over A 1.15-5.2x.

## Notes

- See the path `next-symbol-of-a-prefix-code` if the symbols are asked for one at a time.
- See the path `short-texts-in-a-prefix-code` if the texts are short and the code is fixed.
- See the path `short-blocks-with-codes-of-up-to-15-bits` if each block brings its own code, or codes are longer.
- E needs the sizes of three streams in front (12 bytes here). In texts of 100 bytes that is a large part; from 20 KB on it does not count.
- All versions read up to 8 bytes behind the coded text, so keep spare room there.
- A broken code must be found by another test; here all texts were right.
