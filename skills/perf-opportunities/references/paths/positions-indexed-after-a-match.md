# Positions indexed after a match

Problem: After a match a compressor enters positions that the match covered into its hash table, so that later searches find them.

Search words: rolling hash, lz77, match finder

## Versions

- **A**: every covered position is entered
- **B** `zstd-025`: only the last covered position
- **C**: no covered position
- **D** `zstd-025`: the third position and the last but one
- **E** `zstd-025`: the third position and the last four
- **F** `zstd-024`: every position, but of a match above 384 bytes only the first 192 and the last one

## Go straight to

- use: speed counts: **C**. Gain over A 1.31-3.6x, B 1.00-1.06x, D 1.01-1.10x, E 1.02-1.17x, F 1.33-2.5x.
- use: the size of the output counts (fewest percent): **A**. Gain over B 0.97-1.06x, C 0.97-1.06x, D 0.97-1.06x, E 1.00-1.05x, F 0.99-1.03x. The output size, not a time.

## Notes

- See the path `search-that-finds-few-matches` if tries without success take the time.
- See the path `table-cleared-for-every-input` if the inputs are short, and the clearing of the table takes the time.
- See the path `table-of-recent-positions` if the form of the table is open.
- See the path `matches-that-save-more` if the output must be smaller, and a second table or a later match may be tried.
- Every version looks up the position right behind the match and enters it.
- With text, records and long copies the versions that enter few positions gave an output a few percent larger.
- The measured compressor has one table with one entry in each place, and blocks of 64 KB. A compressor that searches longer gains more from the entered positions.
- Entering only the last position was nearly as fast as entering none, and in no measured kind of data was its output larger than with none; take it unless the last few percent of speed count.
- Not exactly the same result: within a few percent of the compressed size; every output gives the same data back.
