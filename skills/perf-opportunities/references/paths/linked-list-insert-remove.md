# Linked list insert remove

Problem: Insert and take out nodes of a doubly linked list.

Search words: sentinel, intrusive, circular

## Versions

- **A**: null links at both ends, and a branch for each end in every insert and removal
- **B** `capnp-022`: a permanent dummy node at each end, so every node has two neighbours and no branch is needed
- **C** `sqlite-011`: each node points back to the place that points to it, so only the end of the list needs a branch

## Go straight to

- size: any: **B** (`capnp-022`). Gain over A 1.11-1.48x, C 1.06-1.33x.

## Notes

- B needs room for two more nodes in each list.
