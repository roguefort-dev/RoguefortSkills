# Buffer rewritten while a device reads it

Problem: A program writes a buffer anew while the device may still have to read the old content.

Search words: orphan, fence, upload, dynamic buffer

## Versions

- **A**: all pending commands are sent, then the program waits until the device is idle
- **B** `ppsspp-072`: commands are sent only if one of them names the buffer; the program waits only until that one is done
- **C** `filament-127`: a busy buffer gets new memory, the old one is freed when the device is done. Not if only a part is written and the rest must keep its content. Takes more memory.
- **D** `filament-127`: the same, but memory that is idle again is taken first. Not if only a part is written and the rest must keep its content. Takes more memory.
- **E** `filament-127` + `lucene-141`: the same, and after some answers "busy" in a row it no longer asks. Not if only a part is written and the rest must keep its content. Takes more memory.
- **F** `duckstation-007`: every write goes to the next place of a large ring. Not if only a part is written and the rest must keep its content. Takes more memory.
- **G** `duckstation-172`: the number of the last command that used the buffer decides: write directly, or let the device copy the new content in order
- **H** `melonds-110`: two copies of the buffer take turns. Not if only a part is written and the rest must keep its content. Takes more memory.
- **I** `filament-072`: three copies of the buffer take turns. Not if only a part is written and the rest must keep its content. Takes more memory.

## Go straight to

- rate: one large buffer written once a frame (fewest us of the model): **C** (`filament-127`). Gain over A 1.16x, B 1.16x, D 1.00x, E 1.00x, F 1.00x, G 1.08x, H 1.00x, I 1.00x.
  - If only a part is written and the rest must keep its content: **G** (`duckstation-172`). Gain over A 1.08x, B 1.08x.
- rate: one small buffer written hundreds of times a frame (fewest us of the model): **F** (`duckstation-007`). Gain over A 6.1x, B 6.1x, C 1.99x, D 1.03x, E 1.03x, G 1.06x, H 3.2x, I 2.2x.
  - If only a part is written and the rest must keep its content: **G** (`duckstation-172`). Gain over A 5.8x, B 5.8x.
- rate: dozens of buffers, each written once a frame (fewest us of the model): **H** (`melonds-110`). Gain over A 2.7x, B 1.14x, C 1.13x, D 1.00x, E 1.00x, F 1.03x, G 1.27x, I 1.00x.
  - If only a part is written and the rest must keep its content: **B** (`ppsspp-072`). Gain over A 2.4x, G 1.11x.
- rate: written buffers are rarely in use (fewest us of the model): **G** (`duckstation-172`). Gain over A 2.0x, B 1.01x, C 1.01x, D 1.01x, E 1.01x, F 1.00x, H 1.00x, I 1.00x.

## Notes

- This is a counted model with assumed costs for sending, waiting, new memory and copies.
- The ring must wait when it comes round to a place that is still read.
