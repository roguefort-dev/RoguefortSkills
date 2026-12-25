# Last merge of a parallel sort

Problem: Merge the last two sorted runs of a parallel sort; equal keys keep their order.

Search words: merge path, parallel merge, merge sort

## Versions

- **A**: one thread merges while the others wait
- **B** `faiss-085`: the first run is cut into equal pieces, and the places of the cuts are searched in the second run. Needs several free threads.
- **C** `rayon-009`: the longer run is cut in half and its middle searched in the other one, again and again. Needs several free threads.
- **D**: the output is cut into equal pieces; for each cut a search finds how many items come from either run. Needs several free threads.

## Go straight to

- size: any: **D**. Gain over A 1.47-8.2x, B 0.95-3.9x, C 1.01-1.62x.
  - On one thread: **A**.

## Notes

- See the path `merge-runs-of-plain-numbers` if the merge itself is slow, or there are many runs.
- See the path `keys-sorted-on-threads-and-used-in-order` if the question is whether to sort on threads at all.
- The search for a cut must treat equal keys as the merge does, or their order is lost. Lists with different keys do not show the fault.
- The threads were awake already. The output needs memory of its own.
