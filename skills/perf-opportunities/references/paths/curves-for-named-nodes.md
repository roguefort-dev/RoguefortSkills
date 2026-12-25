# Curves for named nodes

Problem: In every frame, each animation curve finds its node by a path of names and sets a number in it.

Search words: string path, binding, cache pointer, resolve, scene

## Versions

- **A** `dolphin-211`: the path is split in each frame; at each step the names of the children are compared
- **B**: the full path of every node is built and compared with the paths of the curves
- **C** `ppsspp-008` + `dolphin-211`: the path is split once; at each step the names of the children are compared
- **D** `ppsspp-008` + `dolphin-211` + `entt-045`: the same with hashes of the names in place of the names
- **E** `ppsspp-008`: the path is turned once into the numbers of the children. Not if nodes are added, removed or moved while the curves run.
- **F** `bevy-056`: each node has a hash of its path; a walk over the list of nodes looks each one up in a table of the curves. Not if nodes are added, removed or moved while the curves run.
- **G** `bevy-056`: the nodes and curves are matched once by that hash; the pairs stand on a list. Not if nodes are added, removed or moved while the curves run.

## Go straight to

- hits: nearly all nodes have a curve: **G** (`bevy-056`). Gain over A 54-157x, B 214-253x, C 34-128x, D 8.2-63x, E 5.1-13x, F 2.8-3.3x.
  - If nodes are added, removed or moved while the curves run: **D** (`ppsspp-008` + `dolphin-211` + `entt-045`). Gain over A 2.5-6.6x, B 22-31x, C 2.0-4.1x.
- hits: about one node in ten has a curve: **G** (`bevy-056`). Gain over A 26-99x, B 1443-1728x, C 15-54x, D 6.1-19x, E 2.6-12x, F 11-16x.
  - If nodes are added, removed or moved while the curves run: **D** (`ppsspp-008` + `dolphin-211` + `entt-045`). Gain over A 4.3-5.3x, B 227-284x, C 2.4-2.9x.
- Anything else: **D** (`ppsspp-008` + `dolphin-211` + `entt-045`), the best over all measured cases without special needs. Gain over A 2.5-6.6x.

## Notes

- D, F and G take equal hashes as equal names: test for that once when names are loaded.
- If the tree changes seldom, take F and make the list again after each change.
- If two children of a node have the same name, B, F and G set both, the others only the first. If two curves have the same path, B takes the first one, the others the last.
