# Dot segments of a path

Problem: Resolve "." and ".." in an absolute path.

Search words: normalize, canonicalize, in-place, url

## Versions

- **A**: the path is split into a list, and each ".." removes itself and its parent from the middle of the list
- **B**: the segments go on a stack; ".." takes one off, and the rest is joined at the end
- **C** `dotnet-032`: the list is walked from its end, and ".." is counted to skip the segments before it
- **D** `dotnet-032`: the same without a list; the text is written from its end into the output
- **E**: forward into the output; each ".." cuts it back to the "/" before
- **F** `envoy-077`: a search for "/." first; without a hit the path is copied, otherwise as E
- **G** `envoy-077` + `dotnet-032`: a search for "/." first, otherwise as C

## Go straight to

- order: no dots or a few: **F** (`envoy-077`). Gain over A 1.52-4.3x, B 1.45-4.2x, C 1.56-4.3x, D 1.07-2.2x, E 1.00-1.73x, G 1.26-2.2x.
- order: about half of the segments are dots: **E**. Gain over A 2.1-2.5x, B 1.01-1.81x, C 1.28-2.2x, D 0.88-1.35x, F 0.97-1.07x, G 1.30-2.2x. Slower than D in "about 300 segments, 45% dots" (compiled with AVX-512).
- order: all the ".." at the end: **D** (`dotnet-032`). Gain over A 1.90-2.7x, B 1.22-1.93x, C 1.28-2.4x, E 1.14-2.0x, F 1.33-1.93x, G 1.28-2.5x.
- Anything else: **F** (`envoy-077`), the best over all measured cases without special needs. Gain over A 1.27-4.3x.
