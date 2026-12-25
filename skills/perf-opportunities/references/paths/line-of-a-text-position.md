# Line of a text position

Problem: Find the line number of positions in a text; an index of the text was made before.

Search words: line index, newline, sorted, source map

## Versions

- **A**: no index: line breaks are counted from the start of the text for each position
- **B** `v8-018`: a table of all line starts, searched by halving
- **C** `v8-018`: the same table; the last line found and the next one are tried first
- **D** `v8-018` + `pebble-012`: the same table; up to 16 entries behind the last line found are tried first
- **E** `oxc-090`: the number of lines before each block of 1 KB; the breaks in the block are counted

## Go straight to

- use: a few dozen positions; size: text of megabytes with line breaks: **E** (`oxc-090`). Gain over B 1.38-2.5x, C 1.17-2.6x, D 1.78-8.4x.
- use: a few dozen positions; size: text of up to about 64 KB with line breaks: **B** (`v8-018`). Gain over A 6.2-1130x, C 0.86-1.30x, D 0.68-3.9x, E 1.01-2.9x. Slower than C in "1024 bytes, lines of 40, 20 questions, rising" (compiled for plain x86-64), D in "1024 bytes, source, 20 questions, rising" (compiled with AVX-512).
- use: thousands of positions; order: rising; shape: text with line breaks: **D** (`v8-018` + `pebble-012`). Gain over B 2.7-4.0x, C 1.00-1.48x, E 3.6-9.2x.
- use: thousands of positions; order: near the last one, or anywhere; shape: text with line breaks: **B** (`v8-018`). Gain over C 1.28-1.99x, D 1.64-4.1x, E 0.96-2.6x.
- shape: text with hardly any line breaks (minified): **B** (`v8-018`). Gain over A 71-23672x, C 1.64-9.4x, D 3.5-33x, E 21-419x.
- Anything else: **B** (`v8-018`), the best over all measured cases without special needs. Gain over A 6.2-23672x.

## Notes

- See the path `lines-of-positions-without-an-index` if no index exists yet.
- See the path `line-of-a-step-in-packed-pairs` if the lines are stored as differences for each step of a program.
- See the path `line-ends-before-a-changing-cut` if no index exists and each position is only known after the last answer.
- In text with ordinary lines the counts for each block take far less memory than the table of line starts.
