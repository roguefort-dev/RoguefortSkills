# Starts that reach a version

Problem: Which of 64 starting points, such as the heads of branches, reach a given version through the links to the parents?

Search words: reachability, bitmask, visited set, set bits

## Versions

- **A**: a full search from each start, with a mark on every version seen
- **B** `git-020`: a search from each start that does not go below the level of the wanted version. Not if no level number is stored with a version.
- **C** `git-020` + `re2-011`: the same, but marks are set only on versions where lines meet. Not if no level number is stored with a version.
- **D** `re2-010`: versions from which the wanted one was not reached stay marked for the next start
- **E** `re2-010` + `git-020`: the same, cut at the level. Not if no level number is stored with a version.
- **F** `esbuild-003`: each version keeps its answer, yes or no, for all later starts
- **G** `esbuild-003` + `git-020`: the same, cut at the level. Not if no level number is stored with a version.
- **H** `redis-010` + `git-020`: one walk from all starts together through a heap sorted by level; each version collects a bit for each start. Not if no level number is stored with a version.
- **I** `box2d-001`: one loop over all versions newer than the wanted one, from old to new: a version reaches it if a parent does. Not if the versions have no known order in which parents come before their children.
- **J** `box2d-001`: the same over a second array that holds the parents in the order of age. Not if the versions have no known order in which parents come before their children. Takes more memory.

## Go straight to

- size: tens of thousands of versions: **J** (`box2d-001`). Gain over A 62-62297x, B 5.5-146x, C 5.4-145x, D 18-525x, E 6.1-20x, F 3.6-472x, G 3.5-15x, H 16-28x, I 1.39-2.2x.
  - If the versions have no known order in which parents come before their children: **G** (`esbuild-003` + `git-020`). Gain over A 18-4163x, B 1.54-9.9x, C 1.49-10x, D 5.0-66x, E 1.31-2.8x, F 1.02-33x, H 1.88-4.8x.
    - If no level number is stored with a version: **F** (`esbuild-003`). Gain over A 17-132x, D 1.11-23x.
- size: hundreds of thousands of versions: **J** (`box2d-001`). Gain over B 4.4-1416x, C 4.2-1420x, E 4.9-47x, F 6.8-1243x, G 6.1-42x, H 15-68x, I 1.77-4.1x.
  - If the versions have no known order in which parents come before their children: **G** (`esbuild-003` + `git-020`). Gain over B 0.72-33x, C 0.68-34x, E 0.79-1.15x, F 1.11-30x, H 1.59-2.5x. Slower than B in "500000 versions, wanted one middle" (compiled with AVX-512), C in "500000 versions, wanted one middle" (compiled for plain x86-64), E in "500000 versions, wanted one middle" (compiled for plain x86-64).
    - If no level number is stored with a version: **F** (`esbuild-003`).
- Anything else: **F** (`esbuild-003`), the best over all measured cases without special needs. Gain over A 17-132x.

## Notes

- See the path `inputs-named-many-times` if every node that is reached has to be marked, and nodes name the same input several times.
- See the path `value-of-a-graph-with-shared-parts` if a value is computed from all nodes that can be reached.
- See the path `versions-ahead-and-behind` if the versions between two branches are to be counted.
- See the path `versions-behind-one-start` if one branch is given and many versions are asked.
- I and J read every version newer than the wanted one, whether a start leads there or not. With one or a few starts close to the wanted version a search that is cut at the level reads much less; that was not measured.
- A, D and F were measured with 20,000 versions only.
- H holds at most 64 starts in one word.
- Answers that stay in the versions (D to G) are for one wanted version only: clear them, or give each question a number of its own.
