# Heights of a tree measured again

Problem: Compute the heights of all boxes of a tree again after the texts of some leaves have changed.

Search words: dirty, relayout, bottom-up

## Versions

- **A**: the whole tree is measured again
- **B** `bevy-051`: each node keeps its height and the width it was measured for; a change clears the entries on the way to the root
- **C** `bevy-051` + `box2d-023`: the same, but clearing stops at the first node that is cleared already
- **D** `box2d-001`: each node keeps only its own height; all sums are made in one backward pass over the array of nodes

## Go straight to

- hits: at most 1% of the nodes changed; use: the own height of a node is cheap: **B** (`bevy-051`). Gain over A 19-8811x, C 0.99-1.01x, D 1.20-482x.
- hits: about 10% of the nodes changed, or fewer if the own height of a node is expensive: **D** (`box2d-001`). Gain over A 6.0-289x, B 1.54-2.9x, C 1.54-2.8x.
- hits: all nodes changed, or the width at the root: **A**. Gain over B 1.00-1.16x, C 1.00-1.05x, D 1.00-1.02x.
- Anything else: **B** (`bevy-051`), the best over all measured cases without special needs. Gain over A 0.86-8811x. Slower than A in "100000 nodes, 20 rounds for a text, all change" (compiled for plain x86-64).

## Notes

- The backward pass needs an array in which every parent lies before its children.
