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

- size: dictionaries shorter than the parts: **F** (`arrow-026` + `envoy-077` + `duckdb-093`). Gain over A 4.3-328x, B 1.08-67x, C 2.4-54x, D 0.98-38x, E 0.92-23x, G 0.88-37x. Slower than G in "half in common: 1000 words, 40 parts of 8192 rows" (compiled with AVX-512).
- size: dictionaries longer than the parts: **A**. Gain over B 0.91-1.11x, C 2.3-214x, D 1.35-89x, E 1.34-87x, F 1.33-3.7x, G 1.36-1.46x.
- Anything else: **F** (`arrow-026` + `envoy-077` + `duckdb-093`), the best over all measured cases without special needs.

## Notes

- See the path `dictionary-rows-in-small-batches` if each row only needs a value worked out from its text.
- F: a dictionary must stay alive and unchanged while its address is remembered, or another one at the same address gets a wrong map.
- Not exactly the same result: within the new dictionary: it may hold words that no row uses, and in another order; every row keeps its text.
