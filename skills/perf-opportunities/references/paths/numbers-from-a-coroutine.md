# Numbers from a coroutine

Problem: One part makes numbers in a loop of its own, and another one takes them.

Search words: generator, ring buffer, yield, iterator

## Versions

- **A**: a switch to the maker and back for each number
- **B** `seastar-100`: the maker fills a buffer with 16 numbers before it switches back. Not if a number must not be made before it is asked for.

## Go straight to

- size: any: **B** (`seastar-100`). Gain over A 8.8-13x.
  - If a number must not be made before it is asked for: **A**.

## Notes

- See the path `steps-of-two-parts-in-turn` if both parts need something from each other at every step.
- With the buffer up to 15 numbers are made that nobody may take. Do not do this if making one has an effect that others see.
