# Openings without a closing mark

Problem: Go through a text with comments and similar parts: for each opening mark find the next closing mark of its kind, or see that there is none.

Search words: parser, quadratic, backtracking, json

## Versions

- **A**: each opening starts a search that goes to the end of the text if there is no closing mark
- **B** `kafka-013`: after a search without a hit, a flag for this kind of mark says that no more searches are needed
- **C**: the last closing mark of each kind is searched once from the end; an opening behind it has none
- **D** `sqlite-001`: the next closing mark of each kind is kept and searched again only when an opening lies behind it
- **E** `simdjson-001`: one pass writes down the places of all closing marks first

## Go straight to

- shape: every opening has its closing mark, but for a single one: **A**. Gain over B 0.96-1.03x, C 1.00-1.53x, D 1.01-1.07x, E 1.76-2.2x.
- shape: many openings have no closing mark, or the text comes from strangers: **B** (`kafka-013`). Gain over A 3.0-80x, C 1.42-1.94x, D 0.97-1.05x, E 1.10-2.3x.
- Anything else: **B** (`kafka-013`), the best over all measured cases without special needs. Gain over A 0.97-80x.

## Notes

- See the path `structure-of-json-text` if the structure of a JSON text is wanted.
- The time of A grows with the square of the length if closing marks are missing. For text from strangers that is a way to stop the program, so take the second case.
