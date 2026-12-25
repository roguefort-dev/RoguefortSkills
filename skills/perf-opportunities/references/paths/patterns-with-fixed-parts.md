# Patterns with fixed parts

Problem: Test many short texts against a pattern that is mostly fixed text.

Search words: like, prefilter, regex, literal, substring search

## Versions

- **A**: a general engine follows all states of the pattern at once, as bits of a word
- **B**: the states are turned into a table before the first text; one read of the table for each character
- **C** `duckdb-044`: a look at the pattern finds that it is only a fixed start, a fixed end, a contained text or a few whole words, and plain comparisons are run
- **D** `envoy-170`: a fixed start and a contained text are tested first, then the table runs over the text
- **E** `mesen2-098`: a map keeps the answer for each text; the engine of A runs for new texts. Takes more memory.
- **F** `mesen2-098`: a map keeps the answer for each text; the table of B runs for new texts. Takes more memory.

## Go straight to

- shape: a fixed start or end, or one contained text, and nothing else: **C** (`duckdb-044`). Gain over A 1.93-3.9x, B 0.89-1.43x, D 1.26-1.77x, E 1.11-10x, F 1.11-9.6x. Slower than B in "api-.+-prod, 500 texts repeat, 5% match" (compiled for plain x86-64).
- shape: whole words, or a fixed start with a class of characters behind it, so that the first characters decide: **B**. Gain over A 1.66-1.99x, C 2.1-2.4x, D 2.1-2.5x, E 4.5-25x, F 4.5-25x.
- shape: the pattern can begin anywhere; hits: the same few hundred texts come again and again: **F** (`mesen2-098`). Gain over A 3.4-3.5x, B 1.22-1.29x, C 1.48-1.56x, D 1.58-1.68x, E 1.00-1.02x.
  - If memory is tight: **B**. Gain over A 2.7-2.8x, C 1.20-1.22x, D 1.29-1.30x.
- shape: the pattern can begin anywhere; hits: the texts differ: **B**. Gain over A 2.7-2.8x, C 1.22-1.23x, D 1.25-1.26x, E 4.7-5.2x, F 3.2-3.8x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.66-2.8x.

## Notes

- See the path `rules-that-need-one-name` if each rule asks for one exact name.
- See the path `repeated-letters-in-a-pattern` if one long text is searched, and the pattern starts with a run of letters.
- See the path `rare-patterns-in-short-texts` if a text is tested against many fixed patterns at once, and nearly none occurs.
- The time to build the table is not measured; a pattern can also need far more states in the table than it has parts, so set a limit.
- The map must be emptied or limited, or it grows with every new text.
- A dot stands for any byte here. If the dot of your engine does not match a line end, the plain comparisons of C must look for one, or the results differ.
- The texts had 10 to 60 characters, and at most about 1 in 5 matched.
