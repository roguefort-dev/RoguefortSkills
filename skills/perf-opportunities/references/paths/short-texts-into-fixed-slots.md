# Short texts into fixed slots

Problem: Copy each text of a column into a slot of 16 bytes: its length, then up to 12 bytes of text with zeros behind them; longer texts keep their first 4 bytes and their place.

Search words: german string, string view, masked load, umbra

## Versions

- **A**: a loop copies byte by byte
- **B**: the copy routine of the library with the length of the text
- **C** `mimalloc-027` + `folly-060`: two loads of fixed size, one from the front and one from the back, which may overlap
- **D** `h2o-077`: 16 bytes are loaded if they lie in one page of memory, else the exact ones; a mask clears the rest. Not if tools that report reads outside of a buffer must run without an exception.
- **E**: 16 bytes are always loaded, and a mask made by two shifts clears the rest. Not if there are no 16 readable bytes behind the last text.
- **F** `velox-080`: 16 bytes are always loaded, and a mask from a table by length clears the rest. Not if there are no 16 readable bytes behind the last text.
- **G** `velox-080`: the same for groups of 8 texts after one test that all of them are short. Not if there are no 16 readable bytes behind the last text.

## Go straight to

- size: any: **F** (`velox-080`). Gain over A 1.97-9.5x, B 1.97-9.4x, C 1.57-7.0x, D 1.28-2.6x, E 1.16-3.3x, G 0.99-1.15x.
  - If there are no 16 readable bytes behind the last text: **D** (`h2o-077`). Gain over A 1.55-3.7x, B 1.55-3.7x, C 1.23-2.7x.
    - If tools that report reads outside of a buffer must run without an exception: **C** (`mimalloc-027` + `folly-060`). Gain over A 1.02-1.38x, B 0.93-1.39x.

## Notes

- See the path `equality-of-short-texts` to compare such slots.
- See the path `order-of-short-texts` if the views are there and are compared or sorted.
- F and G are equally fast; F is simpler.
- The mask must clear the bytes of the next text, or slots of equal texts will not be equal.
