# Handlers of a block in a row

Problem: Call the handlers of a block of instructions, one after the other.

Search words: unroll, template, dispatch, threaded code

## Versions

- **A**: a loop over the list of handlers
- **B** `flycast-020`: one runner for each length, in which the calls stand one below the other; the block keeps the address of its runner

## Go straight to

- size: blocks of 1 to 16 handlers: **B** (`flycast-020`). Gain over A 1.03-1.40x.
- size: blocks of 1 to 4 handlers: **A**. Gain over B 0.83-1.42x. Slower than B in "blocks of 1 to 4 handlers, 10 blocks, ns per handler" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `mode-known-by-the-caller` if the known argument is a mode and not a length.
- The gain comes from calls that the processor can tell apart by their address; with very many blocks it gets small.
- Lists that are longer than the longest runner need the loop or several runners.
