# Drawing that switches between pictures

Problem: Run a list of draws and clears that go to several pictures, some of which are read later, in as few render passes as possible.

Search words: render graph, load action, render target, tile memory

## Versions

- **A**: a pass ends at each change of the picture and at each clear
- **B** `ppsspp-162`: a new pass is joined with the last one if both have the same picture and nothing between them read or needs it
- **C** `pcsx2-269`: one open pass for each picture; it is sent when somebody reads the picture or changes one that it reads
- **D** `duckstation-164`: a clear in the middle of a pass is drawn as a rectangle, so the pass goes on
- **E** `pcsx2-269` + `duckstation-164`: several open passes, and clears as rectangles
- **F** `pcsx2-269` + `duckstation-164` + `ppsspp-198`: the same; a colour or depth picture that no draw of the pass touches is neither loaded nor stored
- **G** `pcsx2-269` + `duckstation-164` + `ppsspp-198` + `ppsspp-031`: the same, and a pass that begins with a clear does not load the old content

## Go straight to

- use: bytes loaded and stored count; shape: draws go to and fro between pictures (fewest MB): **G** (`pcsx2-269` + `duckstation-164` + `ppsspp-198` + `ppsspp-031`). Gain over A 6.9-33x, B 6.9-33x, C 1.39x, D 6.3-32x, E 1.39x, F 1.39x.
- use: bytes loaded and stored count; shape: clears in the middle, draws without depth or pixels (fewest MB): **G** (`pcsx2-269` + `duckstation-164` + `ppsspp-198` + `ppsspp-031`). Gain over A 11x, B 11x, C 6.3x, D 9.7x, E 1.48x, F 1.20x.
- use: the number of passes counts (fewest passes): **E** (`pcsx2-269` + `duckstation-164`). Gain over A 1.89-9.9x, B 1.89-9.9x, C 1.00-1.90x, D 1.79-9.8x, F 1.00x, G 1.00x.

## Notes

- The numbers are counted in a model of a device that draws in tiles; no graphics card was used.
- A clear as a rectangle fills its pixels again, which costs time on some devices.
- G is only right if the clear covers the whole picture; a clear of a part, or of colour without depth, still needs the old content of the rest.
