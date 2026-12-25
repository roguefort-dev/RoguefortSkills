# Line ends before a changing cut

Problem: Tell again and again how many lines end before a cut in a text, while the cut moves.

Search words: line index, newline, memchr

## Versions

- **A**: the places of all line ends before the cut are collected anew for each new cut
- **B**: the line ends before the cut are counted anew for each new cut
- **C** `nginx-020`: the places found so far are kept; a longer cut scans only what is new, a shorter one steps back over the last places
- **D** `nginx-020`: only the count is kept; the text between the old and the new cut is scanned, forwards or backwards
- **E** `nginx-020`: only the count is kept; a shorter cut starts again from the beginning
- **F** `v8-018`: the places of all line ends are collected once, and a binary search answers
- **G** `oxc-090`: the count before each 1 KB is made once; the rest of the block is scanned

## Go straight to

- order: each cut lies behind the last one: **D** (`nginx-020`). Gain over A 7.4-177x, B 2.1-112x, C 1.20-11x, E 0.97-1.07x, F 0.99-13x, G 1.06-6.0x.
- order: the cut also moves back a little; size: about ten questions: **D** (`nginx-020`). Gain over A 6.1-19x, B 1.94-5.3x, C 3.2-9.1x, E 1.32-1.90x, F 4.8-13x, G 1.11-3.0x.
- order: cuts anywhere; size: a text of a few KB, about ten questions: **E** (`nginx-020`). Gain over A 3.0-6.0x, B 0.97-1.34x, C 1.72-3.5x, D 1.04-1.06x, F 1.74-3.2x, G 1.06-1.11x.
- order: the cut also moves back; size: a text of a few KB, hundreds of questions: **F** (`v8-018`). Gain over A 7.9-8.5x, B 3.5-10x, C 1.23-2.4x, D 1.38-7.6x, E 2.7-7.2x, G 3.3-8.4x.
- order: cuts anywhere, or hundreds that also move back; size: a text of hundreds of KB: **G** (`oxc-090`). Gain over A 7.9-156x, B 3.4-71x, C 3.6-24x, D 2.9-42x, E 2.8-43x, F 2.6-12x.
- Anything else: **G** (`oxc-090`), the best over all measured cases without special needs. Gain over A 0.96-156x.

## Notes

- See the path `line-of-a-text-position` if an index of the text exists already.
- See the path `lines-of-positions-without-an-index` if all positions are known before the first answer is needed.
- See the path `line-of-a-step-in-packed-pairs` if the lines are stored as differences for each step of a program.
- What is kept must be thrown away or repaired when the text changes. The time to make the tables of F and G is included.
