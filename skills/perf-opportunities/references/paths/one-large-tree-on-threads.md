# One large tree on threads

Problem: Walk a tree, or many trees, on several threads.

## Versions

- **A**: one task for each tree. Needs several free threads.
- **B**: one thread
- **C** `bevy-120`: inner nodes shared through a queue, leaves done in place. Needs several free threads.
- **D** `bevy-120`: the same, half of the own nodes given away when others wait. Needs several free threads.
- **E** `embree-069`: subtrees below a fixed depth become tasks. Needs several free threads.
- **F** `box2d-001`: nodes stored level by level, each level split. Needs a storage order of its own. Needs several free threads.

## Go straight to

- shape: balanced trees, long chains, or many small trees: **E** (`embree-069`). Gain over A 1.02-3.2x, B 1.97-3.4x, C 1.19-8.1x, D 0.90-3.2x, F 1.04-1.33x.
  - On one thread: **B**.
- shape: nearly all nodes below one child of the root:
  - Compiled for plain x86-64: **D** (`bevy-120`). Gain over A 2.8x, B 2.7x, C 1.41x, E 2.9x, F 1.01x.
    - On one thread: **B**.
  - Compiled with AVX-512 allowed: **F** (`box2d-001`). Gain over A 3.4x, B 3.5x, C 1.97x, D 1.18x, E 3.2x.
    - If the storage order is given: **D** (`bevy-120`). Gain over A 2.9x, B 3.0x, C 1.67x, E 2.7x.
      - On one thread: **B**.
- Anything else: **B**, the best over all measured cases without special needs.
