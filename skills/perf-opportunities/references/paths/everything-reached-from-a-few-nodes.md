# Everything reached from a few nodes

Problem: Collect all nodes of a graph that can be reached from a few given ones.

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

- size: 3,000 nodes: **F** (`sqlite-052`). Gain over A 8.2-25x, B 3.9-17x, C 4.2-9.8x, D 0.93-3.8x, E 0.99-1.45x, G 1.04-1.39x, H 0.95-3.8x.
- size: 1,000,000 nodes; shape: about one link for each node, to any other node: **G** (`sqlite-052`). Gain over A 4.2-13x, B 2.1-8.7x, C 2.3-5.3x, D 7.1-616x, E 1.50-72x, F 0.90-1.21x, H 2.1-8.6x. Slower than F in "1000000 nodes, about 0.9 links, any node, from 1, ns per call" (compiled for plain x86-64).
- size: 1,000,000 nodes; shape: about three links for each node, to nodes near by: **F** (`sqlite-052`). Gain over A 6.0-6.4x, B 3.1-3.4x, C 3.1-3.4x, D 1.04-3.0x, E 1.03-1.28x, G 1.07-1.14x, H 3.1-3.4x.
- Anything else: **F** (`sqlite-052`), the best over all measured cases without special needs.

## Notes

- See the path `functions-that-call-a-marked-function` if a mark goes backwards along the calls.
- Clear the marks of F and G when the number of the call wraps.
- Marks need room for every node, and each thread needs its own.
- Measured with start nodes that come again, so the touched nodes were in the cache.
- Not exactly the same result: within the order of the nodes.
