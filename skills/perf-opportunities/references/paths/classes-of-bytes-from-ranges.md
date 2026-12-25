# Classes of bytes from ranges

Problem: Put characters into classes: two characters get the same class if every rule, a few ranges each, treats them alike.

Search words: equivalence class, character class, alphabet compression

## Versions

- **A**: a label for each character; each rule gives new labels to all characters in its ranges
- **B** `re2-031`: a sorted list of interval ends with a label for each interval; a rule splits the intervals at its borders and gives new labels to those inside
- **C** `re2-031`: the same, but the ends are bits in four words and the labels stand at the ends, so nothing is moved (for 256 values)
- **D**: each rule gets a random word of 64 bits; for each range the place where it begins and the place behind its end are put into a list, which is sorted; one walk switches the words on and off with XOR, and a hash table finds equal words: they are one class. Not if two classes must never be joined by chance.

## Go straight to

- shape: 256 byte values; size: a handful of rules: **C** (`re2-031`). Gain over A 1.93-2.1x, B 1.33-1.66x, D 1.19-1.40x.
- shape: 256 byte values; size: about 64 rules; use: ranges of a few values: **A**. Gain over B 2.4-2.5x, C 1.05-1.08x, D 1.33-1.45x.
- shape: 256 byte values; size: about 64 rules; use: some ranges cover up to a quarter of the values: **D**. Gain over A 1.53-1.70x, B 2.0-2.2x, C 1.27-1.35x.
  - If two classes must never be joined by chance: **C** (`re2-031`). Gain over A 1.21-1.26x, B 1.61-1.65x.
- shape: 256 byte values; size: about 1,000 rules: **D**. Gain over A 3.1-11x, B 4.7-13x, C 3.4-12x.
  - If two classes must never be joined by chance: **A**. Gain over B 1.16-1.51x, C 1.09-1.14x.
- shape: about a million characters; size: any number of rules: **D**. Gain over A 11-3017x, B 1.10-9.1x.
  - If two classes must never be joined by chance: **B** (`re2-031`). Gain over A 1.34-2623x.
- Anything else: **B** (`re2-031`), the best over all measured cases without special needs. Gain over A 0.40-2623x. Slower than A in "bytes, 64 rules, narrow ranges" (compiled with AVX-512).

## Notes

- See the path `marks-on-overlapping-ranges` if the only question is whether a place is covered.
- D: the ranges of one rule must not overlap, because XOR would switch the common part off again. Join them first. The other versions do not mind.
- D: the place behind the last character must fit into the type: 256 does not fit into a byte.
- D: draw the words at random when the program starts if strangers write the rules. Someone who knows the words can make two different sets of rules look equal.
