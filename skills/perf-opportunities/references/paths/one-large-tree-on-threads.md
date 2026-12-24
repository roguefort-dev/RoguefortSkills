# One large tree on threads

Problem: Walk a tree, or many trees, on several threads.

## Versions

- **A**: one task for each tree
- **B**: one thread
- **C** `bevy-120`: inner nodes shared through a queue, leaves done in place
- **D** `bevy-120`: the same, half of the own nodes given away when others wait
- **E** `embree-069`: subtrees below a fixed depth become tasks
- **F** `box2d-001`: nodes stored level by level, each level split

## Go straight to

- balanced trees, chains, or many small trees: **E** (`embree-069`). Faster than A 1.02-3.2x, B 1.97-3.4x, C 1.19-8.1x, D 0.9-3.2x, F 1.04-1.33x.
- nearly all nodes below one child: **F** (`box2d-001`). Faster than A 2.8-3.4x, B 2.7-3.5x, C 1.39-1.97x, D 0.99-1.18x, E 2.9-3.2x. Giving nodes away (D) needs no new layout and is about as fast.
