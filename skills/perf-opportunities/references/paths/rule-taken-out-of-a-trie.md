# Rule taken out of a trie

Problem: Remove one key from a trie in which many keys share nodes.

Search words: radix tree, delete, reference count, prune

## Versions

- **A**: all nodes are cleared and the remaining keys are entered again
- **B** `dpdk-006`: each node counts the keys below it; the way down lowers the counts and cuts the branch off at the first node that falls to zero, and all nodes of the branch are given back
- **C**: each node counts its filled places; from the bottom up, a node that falls to zero is given back
- **D**: no counts: from the bottom up, each node is read as a whole to see whether it is empty
- **E**: only the value of the key is cleared, the nodes stay. Not if new keys keep coming, so that empty nodes would pile up. Takes more memory.

## Go straight to

- size: up to about 10,000 keys: **E**. Gain over A 53-18602x, B 1.71-3.8x, C 1.82-3.7x, D 2.2-5.9x.
  - If new keys keep coming, so that empty nodes would pile up: **C**. Gain over A 28-5788x, B 0.94-1.07x, D 1.17-2.5x.
- size: about 100,000 keys: **E**. Gain over A 15193-15773x, B 1.75-1.81x, C 1.46-1.57x, D 1.76-1.80x.
  - If new keys keep coming, so that empty nodes would pile up: **C**. Gain over A 10077-10402x, B 1.16-1.20x, D 1.15-1.21x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 28-10402x.

## Notes

- See the path `removed-items-readers-may-still-use` if readers walk through the trie without a lock.
- Each time holds one key removed and one entered. The counts of B and C are kept up when a key enters, too.
- C raises or lowers one count for most keys, B one in each node on the way. B needs no list of the way, C walks it back.
- Look a key up before the change. B to E, as timed, damage the trie if a key is removed that is not there; in B and C a key that is entered twice also makes the counts wrong.
- The keys of the test came from a fixed set, twice as many as the trie holds, so E stopped growing. With ever new keys it does not.
- None of these is safe while other threads walk through the trie: a node may be given back only when no reader can hold it.
- Not exactly the same result: within the empty nodes that stay behind in E; every lookup gives the same answer.
