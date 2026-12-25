# Lines of positions without an index

Problem: Find the line numbers of a group of positions in a text of which no index exists yet; making one counts too.

Search words: line index, newline, memchr

## Versions

- **A**: line breaks are counted from the start of the text for each position
- **B** `v8-018`: a table of all line starts is made, then searched by halving
- **C** `v8-018`: the same table; the last line found and the next one are tried first
- **D** `v8-018` + `pebble-012`: the same table; up to 16 entries behind the last line found are tried first
- **E** `oxc-090`: the number of lines before each block of 1 KB is made; the breaks in the block are counted
- **F** `esbuild-004`: no index: the breaks between the last position and the new one are counted, forward or backward
- **G** `esbuild-004`: the positions are sorted if necessary, then one pass over the text

## Go straight to

- use: a few dozen positions; shape: text with line breaks: **G** (`esbuild-004`). Gain over A 2.1-298x, B 1.32-41x, C 1.40-41x, D 1.48-41x, E 1.12-2.6x, F 0.55-6.3x. Slower than F in "1024 bytes, source, 20 questions, near the last" (compiled for plain x86-64).
- use: a few dozen positions; shape: text with hardly any line breaks (minified); size: about 1,000 bytes: **B** (`v8-018`). Gain over A 6.5-31x, C 1.01-1.08x, D 1.22-1.36x, E 2.6-3.6x, F 1.10-2.3x, G 1.10-3.0x.
- use: a few dozen positions; shape: text with hardly any line breaks (minified); size: 64 KB or more: **G** (`esbuild-004`). Gain over A 26-291x, B 3.2-9.2x, C 3.2-9.3x, D 3.2-9.3x, E 1.13-2.3x, F 0.80-6.0x. Slower than F in "65536 bytes, minified, 20 questions, near the last" (compiled with AVX-512).
- use: thousands of positions; order: rising; shape: text with line breaks: **D** (`v8-018` + `pebble-012`). Gain over B 1.91-2.7x, C 1.00-1.23x, E 1.98-5.4x, F 1.31-2.0x, G 1.07-1.53x.
- use: thousands of positions; order: near the last one, or anywhere; shape: text with line breaks: **B** (`v8-018`). Gain over C 1.22-1.76x, D 1.47-3.5x, E 0.84-2.2x, F 0.99-29x, G 1.20-2.4x. Slower than E in "4194304 bytes, lines of 40, 209715 questions, anywhere" (compiled with AVX-512).
- use: thousands of positions; shape: text with hardly any line breaks (minified): **B** (`v8-018`). Gain over C 1.20-1.54x, D 2.0-3.0x, E 14-28x, F 5.3-315x, G 3.3-40x.
- Anything else: **G** (`esbuild-004`), the best over all measured cases without special needs. Gain over A 2.1-298x.

## Notes

- See the path `line-of-a-text-position` if an index was made before.
- See the path `line-ends-before-a-changing-cut` if each position is only known after the last answer.
