# Costly part made with each object

Problem: Make many objects, each with a part that costs time or room and that may never be used, such as a text that describes a metric, or a block of counters.

Search words: lazy initialization

## Versions

- **A**: the part is made together with its object
- **B** `kafka-175` + `envoy-162`: the object keeps an empty place and what the part is made of; the part is made when it is used for the first time

## Go straight to

- hits: up to 1 in 10 parts is ever used: **B** (`kafka-175` + `envoy-162`). Gain over A 3.8-18x.
- hits: every part is used: **A**. Gain over B 0.97-1.00x.
- Anything else: **B** (`kafka-175` + `envoy-162`), the best over all measured cases without special needs. Gain over A 1.00-18x.

## Notes

- What the part is made of must stay as it was until then.
- Whoever reads the counters must show zeros for an object without a block.
- If several threads can be the first to use a part, making it needs a lock or an atomic exchange; that was not measured.
- The memory came from lists of free blocks. With the heap of the system the same work took up to 18 times as long in some runs.
