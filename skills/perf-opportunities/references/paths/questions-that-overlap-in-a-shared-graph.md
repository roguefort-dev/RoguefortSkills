# Questions that overlap in a shared graph

Problem: Answer many questions about nodes of one graph, where the answer of a node follows from its inputs and the inputs are shared.

Search words: demanded bits, visited set, dag

## Versions

- **A**: a hash table of the nodes already worked out is cleared before each question
- **B** `meshopt-013`: the same table, but it is cleared by raising a number that each entry must match
- **C** `folly-039`: the table is cleared once and kept for all questions of the job
- **D** `postgresql-111`: an array with a place for each node, or the node itself, holds the answer with the number of the job
- **E** `box2d-001`: one loop over all nodes from the first to the last works out every answer; a question only reads it. Not if the nodes are not stored with every input before its users.

## Go straight to

- size: any: **E** (`box2d-001`). Gain over A 4.3-3629x, B 3.0-3288x, C 2.8-13x, D 2.9-9.3x.
  - If the nodes are not stored with every input before its users: **D** (`postgresql-111`). Gain over A 1.48-707x, B 1.05-641x, C 0.96-1.37x.

## Notes

- See the path `value-of-a-graph-with-shared-parts` if the values of one node are asked once, or the nodes change between two questions.
- The nodes must not change while the answers are kept.
- E works out all nodes. The single question that was measured reached about a quarter of the graph; if your questions reach only a few nodes of a large graph, take D.
- In A to D a chain of a thousand nodes needs as many nested calls. Take a stack of your own if chains can be long.
- In B and D the number must not come round to an old value; clear everything when it starts again.
