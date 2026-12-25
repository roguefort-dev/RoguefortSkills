# Repeated letters in a pattern

Problem: Find a pattern that starts with "one or more letters of a class", such as [a-z]+ing.

Search words: regex, backtracking, prefilter, literal, quadratic

## Versions

- **A**: a state is stored for each letter taken; if the rest does not fit, the matcher goes back through the states
- **B** `cpython-024`: only the number of letters is kept and counted down
- **C** `re2-010`: the number of letters is counted down, and a bit marks each place where the rest has failed before
- **D** `cpython-024` + `kafka-018`: the number of letters is counted down, without the bits, and a match may start only at the border of a run of letters
- **E** `cpython-024` + `kafka-018` + `curl-010`: the same, and a pattern for the start of the text is tried only there
- **F** `envoy-006`: a table of states that never goes back, tried at each start
- **G** `envoy-006` + `kafka-018`: the same table, tried only at the border of a run
- **H** `curl-010`: the fixed text behind the letters is searched first, then the letters in front of it are counted backwards. Not if no fixed text follows the letters, or a match can reach past a later one.

## Go straight to

- shape: the pattern may stand anywhere, and a fixed text follows the letters: **H** (`curl-010`). Gain over A 5.5-12238x, B 5.1-11063x, C 4.1-137x, D 2.8-60x, E 2.4-60x, F 3.6-8629x, G 2.6-52x.
  - If no fixed text follows the letters, or a match can reach past a later one: **G** (`envoy-006` + `kafka-018`). Gain over A 2.1-256x, B 1.92-231x, C 1.56-3.0x, D 0.95-1.63x, E 0.94-1.30x, F 1.37-167x.
- shape: the pattern may stand only at the start: **G** (`envoy-006` + `kafka-018`). Gain over A 3.0-331x, B 2.8-331x, C 2.9-329x, D 3.0-185x, E 1.15-1.56x, F 2.5-331x, H 1.02-2.4x.
- Anything else: **G** (`envoy-006` + `kafka-018`), the best over all measured cases without special needs. Gain over A 2.1-331x.

## Notes

- See the path `words-in-front-of-a-sign` if the fixed text begins with a sign that cannot belong to the letters in front of it.
- See the path `patterns-with-fixed-parts` if many short texts are tested, and most of the pattern is fixed text.
