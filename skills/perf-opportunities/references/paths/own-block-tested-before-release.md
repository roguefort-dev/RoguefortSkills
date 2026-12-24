# Own block tested before release

Problem: An allocator keeps its live blocks in a linked list and shall notice when somebody gives back an address that is not its own.

## Versions

- **A**: a walk through the list of all live blocks before each release
- **B**: a hash set of the live addresses beside the list
- **C** `varnish-100`: a fixed number in the header in front of the block is compared, no walk. Not if the memory in front of a wrong address may not be readable.
- **D** `varnish-100`: nothing is tested in the normal build; the walk is left to a debug build. Not if callers may give back a wrong address.

## Go straight to

- size: about a hundred live blocks: **D** (`varnish-100`). Gain over A 1.52-1.53x, B 1.39-1.46x, C 1.00x.
  - If callers may give back a wrong address: **C** (`varnish-100`). Gain over A 1.51-1.53x, B 1.39-1.45x.
    - If the memory in front of a wrong address may not be readable:
      - Compiled for plain x86-64: **A**. Gain over B 0.96x.
      - Compiled with AVX-512 allowed: **B**. Gain over A 1.10x.
- size: thousands of live blocks: **C** (`varnish-100`). Gain over A 20-102x, B 1.14-1.25x, D 1.01-1.16x.
  - If the memory in front of a wrong address may not be readable: **D** (`varnish-100`). Gain over A 20-90x, B 0.98-1.25x.
    - If callers may give back a wrong address: **B**. Gain over A 16-89x.
- Anything else: **B**, the best over all measured cases without special needs.

## Notes

- See the path `blocks-kept-in-a-list-by-the-allocator` if several threads wait for the lock of the list.
- Clear the marker when the block is released, so that a second release is noticed too.
- Not exactly the same result: within which wrong addresses are noticed: D notices none, C all that do not carry the marker.
