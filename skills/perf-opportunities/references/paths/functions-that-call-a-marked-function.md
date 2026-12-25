# Functions that call a marked function

Problem: Mark all functions that call a marked one, directly or through others.

Search words: call graph, reachability, worklist, propagation

## Versions

- **A**: the list of all calls is gone through again and again until nothing changes
- **B** `ffmpeg-022`: a list of callers for each function; each newly marked function goes on a list of work
- **C** `ffmpeg-022`: the same, with all lists of callers in one block that is made by counting
- **D** `ffmpeg-022`: passes over the calls, but calls whose caller is marked are taken out of the list
- **E** `curl-015`: a matrix of bits with the callers of each function; the work is a row of bits. Not if there are more than some thousand functions.
- **F**: each function asks those that it calls and remembers the answer. Not if functions can call each other in a circle.

## Go straight to

- size: up to about 1,000 functions; hits: about one in 100 is marked; order: calls in no special order: **E** (`curl-015`). Gain over A 1.42-2.6x, B 5.8-7.2x, C 1.17-1.73x, D 0.91-1.43x, F 1.04-2.1x.
  - If there are more than some thousand functions: **D** (`ffmpeg-022`). Gain over A 1.36-1.83x, B 4.0-7.3x, C 0.82-1.74x, F 0.74-1.93x. Slower than C in "1000 functions, with cycles, one in 100 marked" (compiled with AVX-512), F in "1000 functions, one in 100 marked" (compiled for plain x86-64).
- shape: long chains of calls; order: the first caller is listed first: **C** (`ffmpeg-022`). Gain over A 3.7-217x, B 5.0-8.3x, D 2.0-106x, E 0.98-2.8x, F 1.58-2.0x.
- shape: long chains of calls; order: the last caller is listed first: **D** (`ffmpeg-022`). Gain over A 1.07-2.1x, B 15-42x, C 3.0-4.2x, E 2.9-11x, F 4.6-6.9x.
- hits: nothing is marked: **A**. Gain over B 12-26x, C 1.20-1.97x, D 1.16-1.69x, E 1.19-1.59x, F 5.2-11x.
- size: many thousands of functions; hits: about one in 100 is marked; order: calls in no special order: **D** (`ffmpeg-022`). Gain over A 2.3x, B 5.3-5.6x, C 1.23-1.40x, F 1.08-1.09x.
- hits: about a third are marked; order: calls in no special order: **D** (`ffmpeg-022`). Gain over A 1.60-3.0x, B 8.1-10x, C 1.94-2.4x, E 1.31-1.71x, F 1.17-2.3x.
- Anything else: **D** (`ffmpeg-022`), the best over all measured cases without special needs. Gain over A 0.59-3.0x. Slower than A in "30 functions, nothing marked" (compiled with AVX-512).

## Notes

- See the path `facts-spread-over-a-flow-graph` if more than one mark is carried and joined.
- See the path `everything-reached-from-a-few-nodes` if the lists of callers are there already.
- See the path `answers-spread-until-nothing-changes` if each entry holds its few successors in a table.
- See the path `nodes-visited-until-stable` if the values of the nodes can change several times.
- See the path `values-needed-behind-a-block` if sets of values travel, not one mark.
- A and D need one pass for each step of a chain that is listed from its first caller: choose C if such lists can come.
