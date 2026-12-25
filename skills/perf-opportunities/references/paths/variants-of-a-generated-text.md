# Variants of a generated text

Problem: Keep hundreds of variants of a generated text that share most of their lines.

Search words: shader variant, compression, permutation, intern

## Versions

- **A**: every text is stored whole
- **B** `filament-134`: each different line is stored once; a text is a list of line numbers
- **C** `filament-137` + `filament-134`: lines are also cut at names that the generator numbered (such as _t123); names and the pieces between them are entries

## Go straight to

- use: as few bytes as possible; shape: generated names differ from variant to variant (fewest bytes per byte of text): **C** (`filament-137` + `filament-134`). Gain over A 8.7x, B 5.3x.
- use: as few bytes as possible; shape: generated names are the same in all variants, or missing (fewest bytes per byte of text): **B** (`filament-134`). Gain over A 17x, C 1.00-1.90x.
- use: time to get one text back: **A**. Gain over B 9.7-10x, C 9.7-30x.
- use: time to build the store: **A**. Gain over B 43-51x, C 64-95x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The numbers have 16 bits here: with more than 65,536 entries they must grow.
- Cut only at names that really vary, and keep the line breaks, so that the text comes back exactly.
