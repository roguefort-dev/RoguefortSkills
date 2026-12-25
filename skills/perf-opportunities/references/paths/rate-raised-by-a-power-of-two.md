# Rate raised by a power of two

Problem: Raise the sample rate by 4, 8 or 32.

Search words: oversampling, half-band, polyphase, upsample, interpolation

## Versions

- **A**: doubled again and again, each time with the steep filter that the first step needs
- **B**: the steep filter in the first step, one shorter filter for all later ones
- **C** `r8brain-010`: each later step has the shortest filter that is enough at its place
- **D** `kfr-056`: one step: a stored filter for each phase of the output
- **E** `kfr-055`: a block is transformed, filled up with zeros, and a longer inverse transform gives the output. Not if the output must follow the input without a long delay (live sound).
- **F** `kfr-055`: the same with a transform of twice the length. Not if the output must follow the input without a long delay (live sound).

## Go straight to

- rate: up by 4, 8 or 32: **C** (`r8brain-010`). Gain over A 1.92-4.9x, B 0.99-1.35x, D 4.6-12x, E 1.68-6.8x, F 1.56-5.4x. By 4 there is one later step, and both ways to choose its filter give the same one.

## Notes

- See the path `rate-lowered-by-a-large-factor` if the rate falls.
- See the path `rate-raised-by-a-broken-factor` if the factor is not a power of two.
- See the path `row-made-longer-with-mirrored-weights` if each output needs only 5 inputs.
- The transform was a plain one of radix 2; a good library is faster, so its loss is at most the one shown.
- Not exactly the same result: within what the filters leave of wrong tones: at least 101 dB below the tone, a little different for each version.
