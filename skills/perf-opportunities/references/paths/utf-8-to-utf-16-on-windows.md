# Utf 8 to utf 16 on windows

Problem: Turn valid UTF-8 text into UTF-16.

## Versions

- **A**: a converter of the library that is called through a table of functions for each letter
- **B** `mesen2-102`: the function of the system, called twice: for the length, then for the text
- **C**: a loop of its own without calls, into room that is enough for any text of this length

## Go straight to

- size: about 90 letters, such as a path: **B** (`mesen2-102`). Gain over A 5.8-6.0x, C 1.36x.
- size: about 40 KB; shape: a third of the text is not ASCII: **C**. Gain over A 2.1x, B 1.22x.

## Notes

- Only valid text was used. The versions may treat broken text differently.
