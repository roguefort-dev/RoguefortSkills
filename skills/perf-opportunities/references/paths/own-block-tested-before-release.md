# Own block tested before release

Problem: An allocator keeps its live blocks in a linked list and shall notice when somebody gives back an address that is not its own.

Search words: heap corruption, canary, validation, double free, debug

## Versions

- **A**: a walk through the list of all live blocks before each release
- **B**: a hash set of the live addresses beside the list
- **C** `varnish-100`: a fixed number in the header in front of the block is compared, no walk. Not if the memory in front of a wrong address may not be readable.
- **D** `varnish-100`: nothing is tested in the normal build; the walk is left to a debug build. Not if callers may give back a wrong address.

## Go straight to

- size: about a hundred live blocks: **C** (`varnish-100`). Gain over A 1.50-1.52x, B 1.18-1.22x, D 1.02-1.03x.
  - If the memory in front of a wrong address may not be readable: **D** (`varnish-100`). Gain over A 1.48-1.49x, B 1.16-1.19x.
    - If callers may give back a wrong address: **B**. Gain over A 1.25-1.27x.
- size: thousands of live blocks: **C** (`varnish-100`). Gain over A 20-93x, B 1.07-1.12x, D 0.99-1.05x.
  - If the memory in front of a wrong address may not be readable:
    - Compiled for plain x86-64: **B**. Gain over A 18-86x, D 0.92-0.97x.
    - Compiled with AVX-512 allowed: **D** (`varnish-100`). Gain over A 20-91x, B 1.09-1.13x.
      - If callers may give back a wrong address: **B**. Gain over A 17-84x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.25-86x.

## Notes

- See the path `blocks-kept-in-a-list-by-the-allocator` if several threads wait for the lock of the list.
- Clear the marker when the block is released, so that a second release is noticed too.
- Not exactly the same result: within which wrong addresses are noticed: D notices none, C all that do not carry the marker.
