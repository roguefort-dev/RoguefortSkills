# Words in front of a sign

Problem: Find all places in a text where a fixed text, such as "@" or "-Jan-", stands behind letters or digits.

Search words: regex, inner literal, prefilter, memmem, backtracking

## Versions

- **A**: the pattern is tried at each place: a run of letters is taken as a whole, and if the sign does not follow, one letter after the other is given back; then the search starts again one place later
- **B** `postgresql-135`: no letter is given back, but the search still starts again one letter later. Not if the part in front has no fixed length and can hold the fixed text itself.
- **C** `haproxy-003`: letters are given back, but after a failure the search goes on behind the run. Not if the part in front has no fixed length and can hold the fixed text itself.
- **D** `postgresql-135` + `haproxy-003`: nothing is given back, and the search goes on behind the run. Not if the part in front has no fixed length and can hold the fixed text itself.
- **E**: a vector search looks for the next character with which the pattern can begin, 16 bytes at a time; there the pattern is tested
- **F** `dotnet-029` + `memchr-002`: a vector search finds the fixed text; then the letters or digits in front of it are tested, backwards. Not if the part in front has no fixed length and can hold the fixed text itself.
- **G** `re2-010`: one bit for each place says that a search from there has failed already
- **H** `re2-025`: one vector search asks whether the fixed text occurs at all; only then the plain engine runs
- **I** `envoy-006` + `re2-041`: an automaton that takes one step for each byte; a table maps the 256 bytes to a few classes first

## Go straight to

- shape: a run of letters of any length in front of a sign; hits: the sign does not occur in the text: **H** (`re2-025`). Gain over A 75-5023x, B 66-3619x, C 20-69x, D 9.3-66x, F 0.98-1.06x, G 43-97x, I 39-110x.
- shape: a run of letters of any length in front of a sign; hits: the sign occurs, behind a word or alone: **F** (`dotnet-029` + `memchr-002`). Gain over A 4.6-3341x, B 3.9-2450x, C 3.0-65x, D 2.4-56x, G 3.8-92x, H 5.5-2298x, I 5.1-104x.
  - If the part in front has no fixed length and can hold the fixed text itself: **G** (`re2-010`). Gain over A 1.16-88x, H 0.16-64x, I 0.82-1.40x. Slower than H in "letters and @, words of 6, sign behind one word in 1,000, 1000 bytes" (compiled for plain x86-64), I in "letters and @, words of 60, sign behind one word in 1,000, 1000 bytes" (compiled with AVX-512).
- shape: a fixed number of characters in front of a fixed text, such as two digits and "-Jan-"; hits: from no date to one in 100 bytes: **F** (`dotnet-029` + `memchr-002`). Gain over A 3.3-59x, E 1.66-51x, H 0.84-48x. Slower than H in "two digits and -Jan-, one digit in 3 characters, no date, 1048576 bytes" (compiled with AVX-512).
  - If the part in front has no fixed length and can hold the fixed text itself: **H** (`re2-025`). Gain over A 0.90-57x, E 0.46-49x. Slower than A in "two digits and -Jan-, one digit in 3, a date every 1,000 bytes, 1000 bytes" (compiled with AVX-512), E in "two digits and -Jan-, few digits, a date every 100 bytes, 1048576 bytes" (compiled for plain x86-64).

## Notes

- See the path `start-of-a-pattern-of-classes` if the pattern has no fixed sign, only classes of letters.
- See the path `repeated-letters-in-a-pattern` if the fixed text behind the letters consists of such letters itself, as in [a-z]+ing.
- The plain form needs time that grows with the square of the length of a run.
- Do not walk back past the end of the last match.
