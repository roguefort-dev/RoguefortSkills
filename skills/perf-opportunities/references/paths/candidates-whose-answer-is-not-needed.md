# Candidates whose answer is not needed

Problem: A filter gives candidates (place, string); report the real ones for which at least one rule is waiting at this moment.

Search words: aho-corasick, multi-pattern, regex

## Versions

- **A**: the string is compared with the text, then the rules of the string are asked one by one whether they wait
- **B** `vectorscan-045` + `melonds-042`: the rules are asked first, one flag for each, then the string is compared
- **C**: the string is compared, then one AND of the mask of its groups with the mask of waiting groups
- **D** `vectorscan-045`: the AND of the two masks comes first; a string for which nobody waits is not compared

## Go straight to

- rate: all rules wait: **A**. Gain over B 0.97-1.66x, C 0.90-1.01x, D 0.95-1.49x. Slower than C in "all wait, 5% real, 1 MB of text" (compiled for plain x86-64).
- rate: about half of the rules wait; hits: few candidates are real: **A**. Gain over B 1.75-2.6x, C 0.91-0.98x, D 0.99-1.22x.
- rate: about half of the rules wait; hits: most candidates are real: **D** (`vectorscan-045`). Gain over A 1.53-1.64x, B 1.41-1.45x, C 1.31-1.37x.
- rate: few of the rules wait: **D** (`vectorscan-045`). Gain over A 6.0-18x, B 4.3-8.9x, C 5.9-14x.
- Anything else: **D** (`vectorscan-045`), the best over all measured cases without special needs. Gain over A 0.67-18x. Slower than A in "all wait, 5% real, 1 MB of text" (compiled with AVX-512).

## Notes

- See the path `strings-reported-once` if each string is wanted only the first time.
- See the path `rare-requests-to-a-hot-loop` if the question is what the test for a request costs.
- See the path `candidates-compared-with-a-bucket` if every string counts, and the comparison itself is slow.
- See the path `runs-of-one-byte-in-a-scan` if long runs of one byte produce the many candidates.
- See the path `many-strings-in-a-text` if the search for the strings itself is to be chosen.
- The mask of waiting groups must be kept up to date at each change, before the next candidate is looked at.
- More than 64 groups need several words; or let several rules share a bit, and ask the rules after a hit.
