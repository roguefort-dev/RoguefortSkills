# Check of types with shared parts

Problem: Test a node and all nodes it refers to, directly or through others, where some are shared.

Search words: visited set, depth-first, graph traversal, dag

## Versions

- **A**: every reference is followed, so a shared node is tested once for each path to it
- **B** `esbuild-003`: a hash set of visited nodes, made new for each call
- **C** `esbuild-003`: one hash set, cleared before each call
- **D** `esbuild-003`: one bit for each node, all cleared before each call
- **E** `esbuild-003` + `meshopt-013`: a number for each node; a visited one holds the number of this call, which goes up by one each time
- **F** `postgresql-111`: the result of each node is stored and asked for again; cleared before each call
- **G** `esbuild-003` + `luajit-020`: one mark for each node, whose two values change their meaning with each call. Not if a call can leave nodes out.

## Go straight to

- shape: the same nodes are reached on thousands of paths: **D** (`esbuild-003`). Gain over A 350-363x, B 4.3x, C 2.1x, E 0.96-0.99x, F 1.07-1.09x, G 0.95-0.96x.
- shape: hardly any node is shared; use: a call goes through the whole graph: **A**. Gain over B 4.0-4.6x, C 1.84-2.1x, D 1.01-1.13x, E 1.02-1.17x, F 1.12-1.29x, G 0.94-1.07x.
- shape: hardly any node is shared; use: a call goes through a small part of a large graph: **A**. Gain over B 3.8-3.9x, C 1.38-1.41x, D 1.12-1.13x, E 0.93x, F 2.9-3.0x.
- Anything else: **D** (`esbuild-003`), the best over all measured cases without special needs. Gain over A 0.89-363x. Slower than A in "400 small parts of a large graph: ns per check" (compiled for plain x86-64).

## Notes

- See the path `items-reached-from-roots` if everything that some roots refer to is marked in one walk.
- See the path `nodes-behind-shared-inputs` if the list of all nodes behind one node is wanted.
- A and F never end if a node refers to itself through others; the marks of B to E and G are set before the walk goes on, so they do.
- The marks answer whether all nodes pass. If the result of each single node is wanted, a node met again must give its own result: store it (F).
- When the number of E comes back to 0, clear the array once.
- In G a call that leaves nodes out, or stops at the first failure, spoils the next one.
- In G a node that is made between two calls must get the mark that means "not visited" in the next one.
