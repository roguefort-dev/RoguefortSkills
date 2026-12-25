# Commands with a common run

Problem: Carry out a list of commands in which the same run often comes back: twelve loads that fill a matrix, and the end of it.

Search words: display list, superinstruction, peephole, fusion, macro

## Versions

- **A**: each command goes through the function for its kind
- **B** `ppsspp-071`: at a load the next commands are looked at; if the whole run is there, all twelve values are copied at once

## Go straight to

- hits: 3 of 4 commands belong to such a run: **B** (`ppsspp-071`). Gain over A 1.38-1.45x.

## Notes

- The run must be compared in full before it is skipped. A list that ends inside a run takes the plain way.
- Lists in which the run is rare were not timed; the look ahead is then wasted at each load.
