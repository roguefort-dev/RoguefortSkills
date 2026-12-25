# Version texts read

Problem: Turn a version text such as `1.2.3` or `2.0rc1` into numbers.

Search words: semver, parser, regex, package manager, pep 440

## Versions

- **A**: the end of the numbers is searched; then the text is cut at the dots into new texts, and each is parsed
- **B** `ppsspp-236`: the same, but the pieces are views into the text
- **C** `netty-058`: a general parser goes once through the text and collects the parts in a list
- **D** `haproxy-088`: the shape a.b.c with short numbers is tried first; all others go to the general parser
- **E** `haproxy-088` + `melonds-028`: the same shape, but its result is one packed word. Not if the code behind it needs the parts as a list.
- **F** `sqlite-123` + `melonds-028`: one parser that knows only digits, dots and up to four small numbers, and makes one word; the general parser is its way out. Not if the code behind it needs the parts as a list.
- **G** `haproxy-088` + `sqlite-123` + `melonds-028`: the shape a.b.c first, then the narrow parser. Not if the code behind it needs the parts as a list.
- **H** `simdjson-089` + `sqlite-123` + `melonds-028`: texts of up to 8 bytes at once in one word, then the narrow parser. Not if the code behind it needs the parts as a list.

## Go straight to

- shape: any: **F** (`sqlite-123` + `melonds-028`). Gain over A 7.8-11x, B 5.3-7.1x, C 1.62-2.5x, D 1.49-2.0x, E 0.94-1.66x, G 0.95-0.99x, H 1.06-1.20x.
  - If the code behind it needs the parts as a list: **D** (`haproxy-088`). Gain over A 4.9-6.4x, B 3.3-4.1x, C 1.02-1.24x.

## Notes

- See the path `version-numbers-in-order` if the versions are compared or sorted afterwards.
- See the path `version-written-as-text` for the way back.
- The versions that make one word give the parts packed, the others give a list.
- The version that takes 8 bytes at once reads them from the start of the text: the buffer needs room behind its last text.
- A number that does not fit into the packed word must go to the general parser, not lose bits.
