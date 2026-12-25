# Paths through stages in lane groups

Problem: Lanes that run in groups of 32 take many paths of light through several kinds of work, and at each step each path needs another kind.

Search words: wavefront path tracing, compact, simt, material

## Versions

- **A**: a group takes 32 paths from start to end; at each step it runs every kind of work that one of its lanes needs
- **B** `ffx-046`: a list of waiting paths for each kind of work; the lists are run in a fixed order, one after the other
- **C**: a list for each kind of work, and the longest list runs next
- **D** `ffx-046`: as C, and work that is long and seldom needed has a list of its own
- **E** `ffx-046` + `cycles-084`: as D, and the light tests wait in a pool of their own until it is nearly full or nothing else waits. Takes more memory.

## Go straight to

- size: about a thousand paths, all started together (fewest units per path): **E** (`ffx-046` + `cycles-084`). Gain over A 1.73-1.97x, B 1.11-1.23x, C 1.20-1.44x, D 1.19-1.24x.
  - If memory is tight: **B** (`ffx-046`). Gain over A 1.40-1.78x, C 1.08-1.17x, D 1.01-1.07x.
- size: tens of thousands of paths, all started together (fewest units per path): **D** (`ffx-046`). Gain over A 3.5-3.8x, B 1.03-1.08x, C 1.45-1.85x, E 0.99x.
- use: free places are filled with new paths all the time (fewest units per path): **B** (`ffx-046`). Gain over C 1.01-1.06x.

## Notes

- See the path `branches-of-work-in-idle-lanes` if one item splits into several equal branches while other lanes have nothing to do.
- See the path `programs-in-groups-of-lanes` if each item needs a single program.
- Nothing was timed: a model counts units of work. Assumed for a group of 32 lanes: search 40, surface 30, the long program 200, light test 40, a launch 300, and 0.5 to list a waiting item. With very cheap work the launches and lists cost more than they save.
- The pool of the light tests has twice the size of the other one.
- B has the long work in a list of its own, too. In the case with free places that are filled, C has it as well.
- Not exactly the same result: within rounding, since light from side work can be added in another order.
