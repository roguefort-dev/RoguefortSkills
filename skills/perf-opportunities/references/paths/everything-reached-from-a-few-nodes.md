# Everything reached from a few nodes

Problem: Collect all nodes of a graph that can be reached from a few given ones.

Search words: mark, reachability, worklist, visited set, traversal

## Versions

- **A**: a hash set of reached nodes, and an ordered set of open ones from which the smallest is taken
- **B** `ffmpeg-022`: the same hash set, and the open nodes on a stack
- **C**: a hash set, and the list of reached nodes is also the queue
- **D**: a stack, and a byte for each node of the graph, cleared for each call
- **E**: a stack, and a bit for each node of the graph, cleared for each call
- **F** `sqlite-052`: a stack, and for each node the number of the last call that reached it; nothing is cleared
- **G** `sqlite-052`: the same marks, and the list of reached nodes is also the queue
- **H** `faiss-021`: a byte for each node if the graph is small, else a hash set

## Go straight to

- size: 3,000 nodes: **F** (`sqlite-052`). Gain over A 4.7-40x, B 2.3-30x, C 2.3-8.4x, D 0.93-4.6x, E 0.99-1.38x, G 0.96-1.43x, H 0.93-3.6x.
- size: 1,000,000 nodes; shape: about one link for each node, to any other node: **G** (`sqlite-052`). Gain over A 7.1-13x, B 2.8-7.8x, C 3.0-4.5x, D 11-608x, E 2.5-70x, F 0.89-1.45x, H 2.8-7.8x. Slower than F in "1000000 nodes, about 0.9 links, any node, from 1, ns per call" (compiled for plain x86-64).
- size: 1,000,000 nodes; shape: about three links for each node, to nodes near by: **F** (`sqlite-052`). Gain over A 5.1-5.5x, B 2.2-2.4x, C 2.2-2.4x, D 1.01-3.0x, E 1.07-1.31x, G 1.13-1.18x, H 2.2-2.4x.
- Anything else: **F** (`sqlite-052`), the best over all measured cases without special needs. Gain over A 4.7-40x.

## Notes

- See the path `functions-that-call-a-marked-function` if a mark goes backwards along the calls.
- See the path `objects-of-a-list-each-once` if the list is given and nothing has to be followed.
- See the path `unused-items-in-chains` if what is not reached is to be removed and the uses are counted.
- See the path `inputs-named-many-times` if a mark depends on the path, or nodes name the same input several times.
- Clear the marks of F and G when the number of the call wraps.
- Marks need room for every node, and each thread needs its own.
- Measured with start nodes that come again, so the touched nodes were in the cache.
- Not exactly the same result: within the order of the nodes.
