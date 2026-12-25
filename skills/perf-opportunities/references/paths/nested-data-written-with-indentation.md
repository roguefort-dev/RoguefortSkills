# Nested data written with indentation

Problem: Write nested lists as text, with each element on a line of its own that is indented by its level.

Search words: pretty print, json, serializer

## Versions

- **A**: the line break with its spaces is built for each list; all pieces are collected in a list and joined at the end
- **B** `pebble-058`: the line break with its spaces is built for each list, but everything is appended to one growing text
- **C** `pebble-058`: one prepared line break with spaces for each level, kept for the whole output
- **D** `pebble-058` + `croaring-052`: one long constant text of a line break and many spaces; each level appends the beginning of it
- **E** `pebble-058`: no prepared text: the line break is appended and the spaces are filled straight into the result

## Go straight to

- size: any:
  - Compiled for plain x86-64: **E** (`pebble-058`). Gain over A 7.3-20x, B 1.33-9.2x, C 0.94-4.5x, D 0.83-1.01x. Slower than D in "40 levels, lists of about 30, 2 spaces" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`pebble-058` + `croaring-052`). Gain over A 9.0-21x, B 1.58-9.0x, C 1.11-4.5x, E 1.01-1.22x.

## Notes

- The constant text of D must be long enough for the deepest level. Deeper levels need another way, such as E.
