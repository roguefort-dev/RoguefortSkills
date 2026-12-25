# Draws with changing pictures

Problem: Draw a list of rectangles that use different pictures, with few calls and few bindings.

Search words: texture atlas, bindless, texture array

## Versions

- **A**: a new call at each change of the picture, which is bound each time
- **B** `dolphin-123`: the same, but 8 places are remembered, and a picture that is still in one is not bound again
- **C** `melonds-135`: a draw joins an earlier call with the same picture if it overlaps nothing in between
- **D** `skia-120`: one call takes draws with up to 4 pictures; the shader chooses the picture for each draw
- **E** `skia-120`: the same with up to 8 pictures
- **F** `skia-120` + `dolphin-123`: up to 8 pictures, and 8 places are remembered
- **G** `skia-120` + `melonds-135`: up to 8 pictures, and a draw joins an earlier call if it overlaps nothing in between

## Go straight to

- hits: up to about 12 pictures, each used often (fewest ns by the model): **C** (`melonds-135`). Gain over A 1.49-6.6x, B 1.30-4.7x, D 1.05-2.9x, E 1.05-2.1x, F 1.04-1.75x, G 1.05-1.13x.
- hits: hundreds of pictures, few used twice in a row (fewest ns by the model): **E** (`skia-120`). Gain over A 1.26x, B 1.26x, C 1.19x, D 1.05x, F 1.00x, G 0.99x.
- size: few but large draws (fewest ns by the model): **A**. Gain over B 1.00x, C 1.00x, D 1.13x, E 1.13x, F 1.13x, G 1.13x.
- hits: a single picture (fewest ns by the model): **A**. Gain over B 1.00x, C 1.00x, D 1.15x, E 1.15x, F 1.15x, G 1.15x.

## Notes

- The times come from a model with assumed costs: 1,000 ns for a call, 500 ns for a binding, 1 ns for a pixel and 0.15 ns more if the shader chooses. With other costs another version can win.
- C and G as measured look back over 32 calls at most. Draws may only share a call if all their other settings are equal too.
