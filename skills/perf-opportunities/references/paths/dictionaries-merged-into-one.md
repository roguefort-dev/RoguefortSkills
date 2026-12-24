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

- dictionaries not much longer than the parts: **F** (`arrow-026` + `envoy-077` + `duckdb-093`). Faster than A 4.3-328x, B 1.08-67x, C 2.4-54x, D 0.98-38x, E 0.92-23x, G 0.88-37x. Slower in some cases than G (most in "half in common: 1000 words, 40 parts of 8192 rows", all instructions).
- dictionaries longer than the parts: **B** (`questdb-041`). Faster than A 0.9-1.1x, C 2.5-194x, D 1.43-80x, E 1.42-79x, F 1.41-3.3x, G 1.32-1.51x.
