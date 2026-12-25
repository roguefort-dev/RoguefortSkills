# Rules that need one name

Problem: Tell whether a record with several fields fits any of a list of rules; nearly every rule asks for one exact name, and then for other fields.

Search words: router, matcher

## Versions

- **A**: every rule is tested in full, and each test looks for the name in the record
- **B** `re2-025`: the name is read out of the record once and compared before the other tests of a rule
- **C** `re2-025`: a hash of the name is compared with the hashes of all rules, which stand side by side; a hit is tested in full
- **D** `envoy-170`: the rules stand in a hash map by their name, and rules without a name in a list of their own
- **E** `luajit-036`: the same, but the start value of the hash was searched so that each name lies in one of two places. Not if the rules change while the program runs.
- **F** `mesen2-098`: a hash map keeps for each name that came the numbers of the rules that can fit. Not if the names are mostly new.

## Go straight to

- size: any: **D** (`envoy-170`). Gain over A 1.07-13x, B 1.07-9.8x, C 0.95-2.7x, E 0.95-1.03x, F 1.08-8.3x.

## Notes

- See the path `patterns-with-fixed-parts` if the rules are patterns that contain fixed texts.
- See the path `rules-for-a-tree-node` if the rules ask for small numbers and not for a name.
- See the path `rule-sets-split-for-a-size-limit` if the rules ask for ranges of a few bytes and not for one name.
- With four rules C is as good as D.
- Only "does any rule fit" is asked here. If the first rule counts, compare the hits of the map with those of the list of rules without a name.
- F needs a limit for the number of names: here the map was emptied at 2,500. With new names it was slower than a test of the names.
- Use a hash with a secret start value if strangers choose the names of the rules.
