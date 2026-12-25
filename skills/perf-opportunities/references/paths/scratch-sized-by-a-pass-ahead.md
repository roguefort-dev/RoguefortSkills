# Scratch sized by a pass ahead

Problem: Before each run of a graph a first pass prepares every node, only to find the largest scratch buffer; a second pass prepares them again and writes the commands.

Search words: high-water mark, compute graph, command buffer, dry run

## Versions

- **A**: two passes that both prepare every node; a larger buffer has exactly the size that is needed
- **B**: the first pass works out the sizes only
- **C**: the first pass keeps what it prepared, and the second one only writes commands from it
- **D** `haproxy-077`: as A, but a new buffer is rounded up to steps of 16 MB
- **E** `ggmlvk-034`: one pass with the buffer of the last run; a node that needs more sends what is written, waits, and takes a buffer of exactly its size. Not if the commands written so far cannot be sent and waited for in the middle of a run.
- **F** `ggmlvk-034` + `haproxy-077`: the same, rounded up to steps of 16 MB. Not if the commands written so far cannot be sent and waited for in the middle of a run.
- **G** `ggmlvk-034` + `redis-025`: the same, but a new buffer has at least twice the old size. Not if the commands written so far cannot be sent and waited for in the middle of a run.

## Go straight to

- use: time of the processor for a node: **E** (`ggmlvk-034`). Gain over A 1.83-1.86x, B 1.08-1.46x, C 1.15-1.21x, D 1.83-1.87x, F 0.99-1.00x, G 0.99-1.00x.
  - If the commands written so far cannot be sent and waited for in the middle of a run: **C**. Gain over A 1.54-1.59x, B 0.93-1.22x, D 1.54-1.59x.
- use: waits for the device; rate: the sizes are the same in every run (fewest waits): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 3.8-7.5x, F 2.0-3.0x, G 3.8-5.5x.
- use: waits for the device; rate: the sizes grow a little with every run (fewest waits): **G** (`ggmlvk-034` + `redis-025`). Gain over A 24-32x, B 24-32x, C 24-32x, D 1.60-2.9x, E 31-32x, F 1.76-3.2x.
  - If the commands written so far cannot be sent and waited for in the middle of a run: **D** (`haproxy-077`). Gain over A 8.3-20x, B 8.3-20x, C 8.3-20x.
- use: waits for the device; rate: the sizes change up and down (fewest waits): **D** (`haproxy-077`). Gain over A 1.12-1.87x, B 1.12-1.87x, C 1.12-1.87x, E 2.7-2.9x, F 1.53-1.84x, G 0.96-1.13x.

## Notes

- See the path `memory-that-grows-in-small-steps` if a reserved range of addresses is opened step by step.
- The waits were counted in a model without a device, and they cost nothing in the time of the processor. A real wait can take longer than the preparation of a whole graph, so look at the waits first if sizes change often.
- In the first run E to G wait more than once, as the buffer grows from node to node. A first pass for the first run alone avoids this.
- Steps leave up to one step unused, doubling up to as much again as is needed.
- An old buffer may be freed only after the commands that use it are done.
