# One of many lights by importance

Problem: For a point, choose one of many lights by chance, so that lights that matter more are chosen more often, and return the chance with it.

Search words: light sampling, alias table, cdf, reservoir

## Versions

- **A**: one pass adds up what each light gives here; a second pass finds the chosen one
- **B** `tigerbeetle-017`: one pass that keeps a light with the chance weight / sum so far, with one random number for all
- **C** `tigerbeetle-017`: the same with a new random number for each light
- **D** `cycles-017`: a tree of groups with strength and box; at each level one of two children is chosen by strength and distance. Not if lights change between two choices, so that nothing can be prepared.
- **E**: by strength alone: running sums, searched from the front. Not if lights change between two choices, so that nothing can be prepared.
- **F** `rocksdb-001`: by strength alone: running sums, searched by halving. Not if lights change between two choices, so that nothing can be prepared.
- **G** `redis-022`: by strength alone: a tree of partial sums, which can be changed cheaply. Not if lights change between two choices, so that nothing can be prepared.
- **H** `abseil-018`: by strength alone: a table in which each place holds a light and one other. Not if lights change between two choices, so that nothing can be prepared.
- **I**: every light with the same chance

## Go straight to

- size: about eight lights (fewest scatter at the time of the start, with 300 ns for visibility): **A**. Gain over B 1.00-1.02x, C 0.99-1.00x, D 1.27x, E 2.0x, F 2.0x, G 2.0x, H 2.0x, I 2.6x.
- size: some hundred to some thousand lights (fewest scatter at the time of the start, with 300 ns for visibility): **A**. Gain over B 1.25-1.55x, C 1.00-1.17x, D 1.05-1.33x, E 1.71-3.1x, F 1.68-1.89x, G 1.72-1.79x, H 1.63-1.87x, I 3.3-3.4x.

## Notes

- See the path `weak-lights-tested-by-chance` if every strong light is tested and only the weak ones are left to chance.
- The time of a choice was measured, but the figures of the cases are calculated from it: a test of visibility of 300 ns is assumed after each choice. The dearer that test is, the more A, B and C gain, since their single choices scatter least. If hardly any work follows a choice, D and the choices by strength alone gain instead.
- From some hundred lights on, the lights stood in groups; the eight each had a place of their own. If all lights are far away or close to each other, the choice by strength alone scatters about as little as the exact one.
- Of the versions by strength alone, only G can change one light without making its table anew.
- For a hundred thousand lights no version is recommended. The loops of A to C take far longer for each choice there, but the scatter of the others was not settled. Compare D with A on your own scene.
- Not exactly the same result: within the noise of an estimate: each version has the right mean, but another scatter.
