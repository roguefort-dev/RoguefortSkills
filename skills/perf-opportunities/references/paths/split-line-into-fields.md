# Split line into fields

Problem: Split a line of text at its spaces and use the first two fields, or all of them.

Search words: strtok, memchr, tokenizer, string view

## Versions

- **A**: a new string is made for each field and put on a list
- **B**: a list with the place of each field in the line
- **C** `netty-152`: fields are found one by one, byte by byte, and the search ends when the last field that is used is found
- **D** `memcached-129`: start and end of each field go as 16-bit numbers into an array of fixed size; the whole line is read
- **E** `netty-152`: as C, but the next space is searched 8 bytes at a time in a 64-bit word
- **F** `netty-152`: a mask of the spaces for each 16 bytes, made with one vector comparison; it ends at the last field that is used

## Go straight to

- use: only the first two fields: **E** (`netty-152`). Gain over A 30-1853x, B 8.1-347x, C 1.27-5.0x, D 4.8-378x, F 0.72-2.0x. Slower than F in "200 fields of about 30 bytes, 2 used" (compiled with AVX-512).
- use: all fields: **F** (`netty-152`). Gain over A 7.6-20x, B 2.1-7.0x, C 1.49-5.9x, D 1.85-5.7x, E 0.85-1.52x. Slower than E in "3 fields of about 30 bytes, 3 used" (compiled with AVX-512).
- Anything else: **F** (`netty-152`), the best over all measured cases without special needs. Gain over A 7.6-1913x.

## Notes

- See the path `csv-block-to-columns` if there are quotes, many rows or typed columns.
- See the path `own-file-read-back` if the file is one that the program wrote itself, and numbers are read from it.
- See the path `skip-characters-of-a-set` if the separators are given at run time as sets of characters.
- D has room for 255 spaces, the rest stays in the last field, and for lines below 65,536 bytes.
- Two spaces in a row give an empty field in every version.
- F uses SSE2, which every x86-64 processor has. The last bytes of a line are done one by one.
