# Attribute asked for a few nodes

Problem: A pass over a graph needs an attribute that is computed from the inputs of a node, but it asks only for some nodes.

Search words: visited set, dataflow

## Versions

- **A**: the attribute is computed for all nodes before the pass
- **B** `sqlite-082`: computed when asked for, with all it depends on, and kept in a hash table
- **C** `sqlite-082` + `re2-033`: the same, kept in an array beside the nodes, with a bit for each node that is cleared before the pass
- **D** `postgresql-111` + `meshopt-013`: the same, kept in the node together with the number of the pass. Needs a storage order of its own.
- **E**: the nodes that are needed are marked from the last to the first, then only those are computed in order

## Go straight to

- hits: up to about one node in ten is needed, with all inputs of the nodes asked for: **D** (`postgresql-111` + `meshopt-013`). Gain over A 1.53-968x, B 1.21-2.7x, C 0.99-1.36x, E 0.85-4.8x. Slower than E in "separate formulas, 200 of 20,000 asked, costly attribute" (compiled for plain x86-64).
  - If the storage order is given: **C** (`sqlite-082` + `re2-033`). Gain over A 1.46-892x, B 1.11-2.6x, E 0.85-3.6x. Slower than E in "separate formulas, 200 of 20,000 asked, cheap attribute" (compiled with AVX-512).
- hits: a third to half of the nodes are needed; use: an attribute that costs some ns: **A**. Gain over B 4.9-11x, C 2.5-3.7x, D 2.1-3.5x, E 1.08-2.5x.
- hits: a third to half of the nodes are needed; use: an attribute that costs far more: **E**. Gain over A 1.26-5.0x, B 1.81-5.6x, C 1.26-4.1x, D 0.86-1.92x. Slower than D in "one linked graph, 1 of 20,000 asked, costly attribute" (compiled for plain x86-64).
- hits: most nodes are needed: **A**. Gain over B 1.57-15x, C 1.37-7.4x, D 1.33-7.8x, E 1.04-4.1x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.24-676x. Slower than A in "one linked graph, 2000 of 20,000 asked, cheap attribute" (compiled for plain x86-64).

## Notes

- In B, C and D the function calls itself along the inputs: a long chain can use up the stack, and a circle never ends.
- The number of the pass in D wraps some day: clear all nodes then.
- A and E need nodes whose inputs stand before them.
