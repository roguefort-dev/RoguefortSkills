# Dictionaries merged into one

Problem: Join parts of a column that each have codes and a dictionary of their own.

## Versions

- **A**: every row becomes its text, which is looked up in the new dictionary
- **B** `questdb-041`: each code is translated through a map that is filled when a code first appears
- **C**: whole dictionaries merged, the index of the result built anew for each part
- **D** `arrow-026`: the index of the merged dictionary stays open between parts
- **E** `arrow-026` + `envoy-077`: the same, and an identical map is noticed so the codes are copied
- **F** `arrow-026` + `envoy-077` + `duckdb-093`: the same, and a dictionary at the same address reuses its map
- **G** `arrow-026` + `datafusion-093`: long dictionaries are first cut down to the words in use

## Go straight to

- size: dictionaries shorter than the parts: **F** (`arrow-026` + `envoy-077` + `duckdb-093`). Gain over A 4.5-339x, B 0.92-70x, C 2.4-56x, D 0.93-39x, E 0.79-24x, G 0.77-39x. Slower than E in "half in common: 1000 words, 40 parts of 8192 rows" (compiled with AVX-512), G in "half in common: 1000 words, 40 parts of 8192 rows" (compiled for plain x86-64).
- size: dictionaries longer than the parts: **A**. Gain over B 0.96-1.19x, C 3.8-262x, D 2.2-110x, E 2.2-109x, F 2.2-4.6x, G 1.52-1.55x.
- Anything else: **F** (`arrow-026` + `envoy-077` + `duckdb-093`), the best over all measured cases without special needs.

## Notes

- See the path `dictionary-rows-in-small-batches` if each row only needs a value worked out from its text.
- See the path `counts-over-parts-with-own-dictionaries` if only the counts of equal texts are wanted, not new codes.
- See the path `join-codes-of-two-dictionaries` if two columns are joined on equal texts, and no new column is needed.
- F: a dictionary must stay alive and unchanged while its address is remembered, or another one at the same address gets a wrong map.
- Not exactly the same result: within the new dictionary: it may hold words that no row uses, and in another order; every row keeps its text.
