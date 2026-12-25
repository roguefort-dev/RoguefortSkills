# Queue of paths that shrinks

Problem: Many paths take one step in each round, and some end in each round; go on until all have ended.

Search words: compact, swap-remove, active list, wavefront

## Versions

- **A**: each place has a flag; every round walks all places and passes over the dead ones
- **B** `haproxy-012`: a list of the living places, which is written anew in each round; the states stay where they are
- **C** `envoy-011`: after each round the living states are moved to the front, in order. Not if other code holds the place of a path.
- **D** `entt-002`: after each round the living states from the back are moved into the holes in front. Not if other code holds the place of a path. Not if the paths must keep their order.
- **E** `entt-002`: the same, but only when less than half of the places are alive. Not if other code holds the place of a path. Not if the paths must keep their order.
- **F** `entt-002`: the round goes from the back to the front; the last living state takes the place of a path that ends, at once. Not if other code holds the place of a path. Not if the paths must keep their order.

## Go straight to

- rate: about 30 in 100 paths end in each round: **B** (`haproxy-012`). Gain over A 1.52-1.92x, C 1.40-2.2x, D 1.12-1.47x, E 1.17-1.41x, F 1.00-1.35x.
- rate: about 3 in 100 paths end in each round: **F** (`entt-002`). Gain over A 1.68-4.0x, B 1.03-1.29x, C 1.78-4.5x, D 1.25-1.47x, E 1.42-1.74x.
  - If other code holds the place of a path: **B** (`haproxy-012`). Gain over A 1.59-3.1x.
- Anything else: **B** (`haproxy-012`), the best over all measured cases without special needs. Gain over A 1.52-3.1x.

## Notes

- The states lie in one array for each field, and a step touches 24 bytes of a path. The set-up of all states is in the time of every version.
- B keeps the order of the paths and their places.
- Not exactly the same result: within the order of the paths, on which the result must not depend.
