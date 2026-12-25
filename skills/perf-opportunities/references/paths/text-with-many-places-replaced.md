# Text with many places replaced

Problem: Replace known, sorted places of a text by another text and give the result as a new text.

Search words: splice, substitution, single pass

## Versions

- **A**: every stretch between two places becomes a text of its own; at the end all are joined
- **B**: the text is copied byte by byte, with a test for the next place
- **C** `luajit-112`: a list of borrowed stretches is made, their lengths are added up, then they are joined
- **D** `curl-088`: the stretches are appended one by one to a text that grows
- **E** `datafusion-090`: the final size is worked out first; each stretch is copied straight from the source to its place
- **F** `datafusion-090`: the same, and a stretch of up to 16 bytes is copied with one load and one store of 16 bytes

## Go straight to

- size: any: **F** (`datafusion-090`). Gain over A 2.3-22x, B 1.52-48x, C 1.25-8.9x, D 1.36-7.0x, E 0.97-6.9x.

## Notes

- See the path `stream-with-few-changed-places` if the places must first be found in the text.
- Measured with 3 to 20,000 places and stretches of some bytes to 8,000 bytes. F is far ahead only if the stretches are short and the places are many; else it is equal to E or a little ahead.
- The copy of 16 bytes is used only where source and target still have 16 bytes; near the end the exact length is copied.
- F also copies the new text with 16 bytes at a time, so it needs a copy of it with 16 bytes of room behind.
