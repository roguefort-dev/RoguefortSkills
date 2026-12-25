# Read fields of a stream

Problem: Read commands with fields of 1 to 4 bytes from a stream and hand each one to a handler.

Search words: command buffer, unaligned, interpreter

## Versions

- **A**: each field is read with a virtual call to the reader, and each command goes to a virtual handler
- **B** `dolphin-038`: the place in the data is a plain pointer that moves on; the handler is virtual. Not if the data does not lie in one piece of memory.
- **C** `dolphin-339`: the decoder is made by the compiler for its handler, so the handler is no call; the reader is virtual
- **D** `duckstation-105`: reader and handler are classes that nothing extends, and their types are known: no virtual call is left
- **E** `dolphin-038` + `dolphin-339`: a plain pointer, and a decoder made for its handler. Not if the data does not lie in one piece of memory.

## Go straight to

- size: any: **E** (`dolphin-038` + `dolphin-339`). Gain over A 2.2-5.1x, B 1.17-1.59x, C 2.1-4.8x, D 0.92-1.39x.
  - If the data does not lie in one piece of memory: **D** (`duckstation-105`). Gain over A 2.0-4.5x, C 1.90-4.0x.

## Notes

- Test the length of a command once before its fields are read, or a cut stream is read past its end.
- Every reader here read from one piece of memory. A reader of a known type that has to fetch the next piece was not timed.
