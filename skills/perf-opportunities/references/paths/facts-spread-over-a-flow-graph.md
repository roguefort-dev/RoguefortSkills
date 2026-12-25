# Facts spread over a flow graph

Problem: Carry facts along the edges of a flow graph, joining them where edges meet, until nothing changes.

Search words: dataflow, worklist, fixpoint, liveness

## Versions

- **A**: a stack of waiting nodes that starts with the first node; the node found last is taken next
- **B** `stockfish-023`: the stack starts with all nodes, sorted so that the first in flow order is taken first; changed nodes are put on top
- **C**: a queue of waiting nodes that starts with the first node; the node found first is taken next
- **D** `curl-015`: one bit for each waiting node, numbered in flow order; the lowest is taken next
- **E** `ffmpeg-022`: passes over all nodes in flow order; a node whose input has not changed is skipped

## Go straight to

- shape: branches that meet again, or ordinary loops: **E** (`ffmpeg-022`). Gain over A 1.24-3.5x, B 0.85-1.21x, C 1.49-2.1x, D 0.97-1.20x. Slower than B in "30 nodes, branches that meet again, per node" (compiled for plain x86-64).
- shape: dispatch loops, where one node leads to hundreds of others and nearly all lead back: **C**. Gain over A 1.41-1.73x, B 1.74-2.0x, D 2.1-2.8x, E 1.17-1.29x.
- Anything else: **E** (`ffmpeg-022`), the best over all measured cases without special needs. Gain over A 1.10-3.5x.

## Notes

- See the path `answers-spread-until-nothing-changes` if an entry only turns from "not known" to "won".
- See the path `cheapest-form-of-shared-values` if each value depends on finished values and there are no loops.
- See the path `functions-that-call-a-marked-function` if only one mark is passed on along the calls.
- See the path `nodes-visited-until-stable` if the nodes keep numbers that do not follow the flow.
- See the path `values-needed-behind-a-block` if the facts are sets of values that are still needed.
- See the path `passes-repeated-until-nothing-changes` if several passes change the program one after the other.
- See the path `states-saved-before-each-block` if the order is settled, and the copies of the state take the time.
- See the path `sets-passed-along-edges` if the facts are sets of numbers, and the form of a set is open.
- Flow order: each node after all nodes that lead to it, except along the edges that go back in a loop. The times include working it out; keep it if the graph stays the same.
- The result does not depend on the order only if joining facts can never go back and forth: a fact may change only towards "unknown".
