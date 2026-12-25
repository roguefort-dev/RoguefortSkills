# Text for a page mostly clean

Problem: Replace the characters & < > " ' of a text by names such as &amp; and hand the text on; most texts hold none of them.

Search words: html escape, memchr, borrow, copy-on-write

## Versions

- **A**: always a new text that grows character by character
- **B**: always a new text, with room for the length of the input from the start
- **C** `postgresql-125`: always a new text; the runs between two special characters are copied as blocks
- **D**: a search for the first special character; if there is none, the text itself is returned, else as B from the start. Not if the caller always needs a new text and cannot take the old one instead.
- **E** `nginx-093`: a first pass adds up the extra length with a table; 0 returns the text itself, else a second pass fills memory of the exact size. Not if the caller always needs a new text and cannot take the old one instead.
- **F** `nginx-093`: the same, the first pass with 16 bytes at a time. Not if the caller always needs a new text and cannot take the old one instead.
- **G** `nginx-093` + `postgresql-125`: as F, and the second pass copies runs as blocks. Not if the caller always needs a new text and cannot take the old one instead.
- **H** `nats-065` + `postgresql-125`: one pass; a new text is begun only at the first special character, and runs are copied as blocks. Not if the caller always needs a new text and cannot take the old one instead.

## Go straight to

- size: 5 to 40 bytes: **F** (`nginx-093`). Gain over A 1.70-4.2x, B 1.35-2.4x, C 1.47-1.68x, D 0.96-1.72x, E 1.18-1.32x, G 1.03-1.52x, H 1.08-1.51x.
  - If the caller always needs a new text and cannot take the old one instead: **C** (`postgresql-125`). Gain over A 1.01-2.6x, B 0.80-1.59x. Slower than B in "5 to 40 bytes, 1 character in 8, ns per text" (compiled with AVX-512).
- size: 150 bytes and more; hits: from none to a few special characters in each text: **H** (`nats-065` + `postgresql-125`). Gain over A 1.78-14x, B 1.57-14x, C 1.02-1.26x, D 0.95-1.92x, E 1.36-3.5x, F 0.89-1.31x, G 0.90-1.23x. Slower than F in "150 to 250 bytes, all clean, ns per text" (compiled with AVX-512), G in "150 to 250 bytes, 1 text in 10 to change, ns per text" (compiled with AVX-512).
  - If the caller always needs a new text and cannot take the old one instead: **C** (`postgresql-125`). Gain over A 1.70-12x, B 1.41-11x.
- size: 150 bytes and more; hits: 1 character in 8 is special: **F** (`nginx-093`). Gain over A 1.20-1.45x, B 1.15-1.25x, C 1.12-1.23x, D 1.16-1.25x, E 1.08-1.09x, G 1.14-1.23x, H 1.15-1.23x.
  - If the caller always needs a new text and cannot take the old one instead: **C** (`postgresql-125`). Gain over A 1.00-1.23x, B 0.93-1.10x.
- Anything else: **C** (`postgresql-125`), the best over all measured cases without special needs. Gain over A 1.00-12x.

## Notes

- See the path `signs-of-markup-written-as-names` if the text is appended to a page and never handed on by itself.
- See the path `text-written-with-escapes` if the text is written as JSON.
- Measured with texts of up to 20,000 bytes; every new text was freed again.
- A version that can return the text itself needs a caller that keeps this text alive and unchanged as long as the result is used.
