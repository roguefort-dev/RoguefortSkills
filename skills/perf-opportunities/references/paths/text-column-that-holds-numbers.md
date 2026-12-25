# Text column that holds numbers

Problem: Store a column of texts in blocks of 1,024 values, where the texts are often numbers, addresses or a few words, so that every text comes back exactly.

Search words: compression, fsst, columnar, front coding, encoding

## Versions

- **A**: always the texts and their lengths
- **B** `duckdb-071`: a dictionary with codes of one byte if a block has at most 255 different texts, else text
- **C** `victoriametrics-066`: one value for the whole block if all are equal; numbers of 1 to 8 bytes with the smallest and largest one; else text
- **D** `victoriametrics-066`: the same, and also a dictionary for up to 8 different texts and 4 bytes for network addresses
- **E** `victoriametrics-066` + `duckdb-071`: all forms of D, and the dictionary of B before text is chosen

## Go straight to

- use: the stored size counts; shape: from 2 to 255 different texts in a block (fewest bytes per value): **B** (`duckdb-071`). Gain over A 4.9-8.8x, C 1.40-8.8x, D 1.00-1.40x, E 1.00-1.40x.
- use: the stored size counts; shape: one text in a whole block, or whole numbers (fewest bytes per value): **C** (`victoriametrics-066`). Gain over A 2.7-1022x, B 2.7-90x, D 1.00x, E 1.00x.
- use: the stored size counts; shape: network addresses (fewest bytes per value): **D** (`victoriametrics-066`). Gain over A 3.8x, B 3.8x, C 3.8x, E 1.00x.
- use: the stored size counts; shape: free text, numbers with leading zeros, or a text among the numbers (fewest bytes per value): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x.
- use: rows with a number in a range are searched; shape: one text in a whole block, or whole numbers: **D** (`victoriametrics-066`). Gain over A 11-355x, B 0.77-113x, C 0.99-1.05x, E 1.00-1.02x. Slower than B in "status codes, numbers in a range" (compiled for plain x86-64).
- use: rows with a number in a range are searched; shape: a few words or addresses, none of them a number: **D** (`victoriametrics-066`). Gain over A 94-757x, B 0.96-756x, C 95-757x, E 0.95-1.00x.
- use: rows with a number in a range are searched; shape: free text, numbers with leading zeros, or a text among the numbers: **A**. Gain over B 0.99-1.00x, C 0.99-1.01x, D 0.99-1.01x, E 0.99-1.00x.
- use: blocks are written, or read back as text: **A**. Gain over B 0.87-84x, C 0.99-75x, D 0.89-107x, E 0.99-108x. Slower than B in "free texts, load" (compiled with AVX-512), D in "free texts, load" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Storing and reading back as text take many times as long with every other form than with plain text. These forms pay if the column is seldom written and often searched, or if the size counts.
- Numbers are stored as numbers only if they give back the same text; "007" stays text.
- A block of numbers knows its smallest and largest value. About half of the blocks lay outside of the searched range here and were skipped.
- The codes of B are not packed below one byte.
- For free text all versions store and load the same bytes with the same code; differences between them there are chance.
