# Queue by priority then age

Problem: Take the entry with the smallest priority, a float, out of a queue, the oldest one among equals, and put in a new one that is due later and may land anywhere among the waiting ones.

Search words: event queue, tie break, sequence number, binary heap

## Versions

- **A**: a sorted linked list; a new entry walks from the smallest one on past all that are not larger
- **B** `duckstation-060`: a sorted array with the smallest entry at the end; a new entry moves the smaller ones up, one by one
- **C** `duckstation-060` + `filament-003`: the same, but priority and running number are one whole number of 64 bits, so one comparison decides
- **D** `ffmpeg-005`: a binary heap that compares the priority and, if equal, a running number
- **E** `ffmpeg-005` + `filament-003`: a binary heap with priority and running number in one whole number of 64 bits
- **F** `ffmpeg-005` + `filament-003`: the same heap with two children for each entry, but written like the next one
- **G** `lucene-110` + `filament-003`: the same number in a heap with four children for each entry; the smallest child is found in a loop with a branch
- **H** `lucene-110` + `rayon-020` + `filament-003`: the same, but the smallest of the four children is chosen from two pairs without a branch

## Go straight to

- size: about 16 entries wait: **C** (`duckstation-060` + `filament-003`). Gain over A 1.79-2.0x, B 1.10-1.28x, D 2.2-2.6x, E 1.37-1.71x, F 1.24-1.48x, G 1.33-1.47x, H 0.95-1.11x.
- size: 200 entries or more wait: **H** (`lucene-110` + `rayon-020` + `filament-003`). Gain over A 8.2-267x, B 2.7-36x, C 2.9-45x, D 1.94-3.5x, E 1.49-1.91x, F 1.33-1.79x, G 1.49-2.3x.
- Anything else: **H** (`lucene-110` + `rayon-020` + `filament-003`), the best over all measured cases without special needs. Gain over A 1.63-267x.

## Notes

- See the path `queue-that-gives-the-smallest-first` if entries with equal priority may leave in any order.
- See the path `waiting-versions-by-date` if the key is a whole number such as a date.
- See the path `items-taken-smallest-first-after-filling` if all entries are put in first and then taken out.
- One number: turn over all bits of a negative priority and only the sign bit of any other one, and put the running number into the low half. Then the order of whole numbers without a sign is the wanted one.
- Leave out NaN. As a whole number -0 comes before 0, so add 0.0 to each priority first if both must count as equal.
- The running number of C to H has 32 bits. After about four billion entries it begins again, and entries with equal priority change places. A and B need none.
- G and H as measured: an entry has 16 bytes, and the array begins so that the four children of an entry lie in one cache line.
- The place of a new entry decides for A to C. As measured, new entries landed anywhere among the waiting ones. A takes one step for each entry in front of the new one, and so do the moves of B and C. If new entries always belong near the front, A to C have little to do at any length; this was not timed.
