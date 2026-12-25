# Own file read back

Problem: A program reads a text file that it wrote itself in a fixed layout, but that people may have changed.

Search words: parser, regex, fallback, lockfile

## Versions

- **A**: a parser for the whole format builds a tree, tries each form of a value in turn, and the records are taken from the tree
- **B** `uv-021`: the same, but the first sign of a value decides its form
- **C** `simdjson-006`: the parser for the whole format fills the records directly, without a tree. Not if a file with a name given twice, or with a field left out, must be refused.
- **D** `folly-048`: a parser for exactly the layout that the program writes; at the first difference A reads the file from the start
- **E** `folly-048` + `ppsspp-236`: the same, and the records point into the text. Not if the text of the file is freed while the records are in use.
- **F** `folly-048` + `ppsspp-236` + `netty-152` + `mesen2-082`: the same, and the end of each text is found 16 bytes at a time. Not if the text of the file is freed while the records are in use.
- **G** `folly-048` + `ppsspp-236` + `memcached-129`: one pass lists the places of all quotes, and the records are made from that list; else A. Not if the text of the file is freed while the records are in use.
- **H** `folly-048` + `ppsspp-236` + `netty-152` + `mesen2-082` + `simdjson-006`: as F, but at a difference C reads the file. Not if a file with a name given twice, or with a field left out, must be refused. Not if the text of the file is freed while the records are in use.

## Go straight to

- shape: the file is almost always as the program wrote it: **F** (`folly-048` + `ppsspp-236` + `netty-152` + `mesen2-082`). Gain over A 17-18x, B 17-18x, C 12x, D 3.7-3.9x, E 1.73-1.77x, G 1.32-1.42x, H 0.97-1.00x.
  - If the text of the file is freed while the records are in use: **D** (`folly-048`). Gain over A 4.6-4.7x, B 4.6x, C 3.1-3.2x.
- shape: the file has been changed by hand: **C** (`simdjson-006`). Gain over A 1.25-1.30x, B 1.23-1.31x, D 1.25-1.60x, E 1.27-1.46x, F 1.24-1.44x, G 1.26-1.33x, H 0.99-1.06x.
  - If a file with a name given twice, or with a field left out, must be refused: **A**. Gain over B 0.96-1.01x, D 1.00-1.28x, E 0.99-1.12x, F 0.97-1.11x, G 1.00-1.02x.
- Anything else: **D** (`folly-048`), the best over all measured cases without special needs. Gain over A 0.78-4.7x. Slower than A in "comment in the last line, per line" (compiled with AVX-512).

## Notes

- See the path `one-choice-from-a-long-index-reply` if only one record of a long reply is wanted.
- See the path `split-line-into-fields` if only a line of plain fields is to be split.
- The strict parser must refuse everything that it does not know, and never guess.
