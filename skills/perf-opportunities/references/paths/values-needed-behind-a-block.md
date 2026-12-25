# Values needed behind a block

Problem: Find out which values are still needed at the start and at the end of each block, by going through the blocks until nothing changes.

Search words: liveness, dataflow, worklist, postorder

## Versions

- **A**: all blocks from the first to the last, again and again; each word of a set is tested with a branch
- **B** `zstd-079`: the same order; the changes of all words are joined with OR and tested once
- **C** `stockfish-023`: all blocks from the last to the first; a branch for each word
- **D** `stockfish-023` + `zstd-079`: from the last to the first; one test for each set
- **E** `ffmpeg-022` + `zstd-079`: a list of the blocks that wait, newest first; a block whose set grew puts its predecessors into the list
- **F** `curl-015` + `zstd-079`: the blocks that wait are bits of a set; the last one is taken first

## Go straight to

- size: up to 400 blocks: **E** (`ffmpeg-022` + `zstd-079`). Gain over A 14-183x, B 9.3-76x, C 1.02-4.8x, D 1.23-3.3x, F 0.91-1.11x.
- size: 2,000 blocks, up to 128 values: **C** (`stockfish-023`). Gain over A 215-216x, B 250-277x, D 1.32-1.36x, E 2.6-3.0x, F 2.8-3.2x.
- size: 2,000 blocks, about 1,000 values: **D** (`stockfish-023` + `zstd-079`). Gain over A 260-275x, B 106-120x, C 1.20-1.27x, E 2.1-2.2x, F 2.2x.
- Anything else: **E** (`ffmpeg-022` + `zstd-079`), the best over all measured cases without special needs. Gain over A 14-183x.

## Notes

- See the path `values-alive-at-each-block` if the sets take too much memory.
- See the path `facts-spread-over-a-flow-graph` if another kind of fact is spread along the flow.
- See the path `answers-spread-until-nothing-changes` if each entry has only yes or no, and yes spreads backwards from a few.
- See the path `nodes-visited-until-stable` if a node has one value instead of a set.
- See the path `functions-that-call-a-marked-function` if one mark travels along calls.
- The numbers of the blocks followed the order of the source. If they do not, sort the blocks along the flow first.
- Both lists of waiting blocks need the predecessors of each block. Making those was not in the time.
