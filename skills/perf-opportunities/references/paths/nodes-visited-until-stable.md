# Nodes visited until stable

Problem: Visit the nodes of a graph until nothing changes any more; a node whose value has changed makes its users wait for another visit.

Search words: worklist, fixpoint, dataflow

## Versions

- **A**: the waiting nodes are in an ordered set, smallest number first
- **B** `curl-015`: one bit for each waiting node, smallest number first
- **C** `curl-015` + `tokio-004`: the same, with a second level of bits that says which words are not zero
- **D**: a queue, and a flag for each node so that it waits only once
- **E** `ffmpeg-022`: rounds: a list of the nodes for this round, and a list with flags for the next one
- **F**: all nodes are visited in every round, until a round changes no node that it has already passed

## Go straight to

- size: about 30 nodes; order: the numbers follow the graph: **F**. Gain over A 6.2-6.3x, B 1.83-1.88x, C 2.2-2.3x, D 1.53-1.55x, E 1.76-1.82x.
- size: about 30 nodes; order: the numbers do not follow the graph: **D**. Gain over A 4.2-4.5x, B 1.21-1.29x, C 1.44-1.55x, E 1.27-1.34x, F 1.11-2.2x.
- size: 1,000 nodes or more: **D**. Gain over A 3.3-6.3x, B 1.12-3.8x, C 1.09-1.80x, E 0.95-1.13x, F 2.3-6.7x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 3.3-6.3x.

## Notes

- See the path `facts-spread-over-a-flow-graph` if the nodes can be numbered in the order of the flow.
- See the path `functions-that-call-a-marked-function` if each node only gets one mark that is never taken back.
- See the path `values-needed-behind-a-block` if each node has a set of values.
- See the path `answers-spread-until-nothing-changes` if each answer is only won or not won and never changes back.
- See the path `passes-repeated-until-nothing-changes` if whole passes over a program are repeated, not visits to nodes.
- See the path `states-saved-before-each-block` if copies of the states take the time, not the order of the visits.
- See the path `rewrite-a-list-until-nothing-changes` if a list of instructions is rewritten in place.
- The end result is the same in every order only if values change in one direction, such as sets that only grow.
