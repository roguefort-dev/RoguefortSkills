# Written lines pushed out of the cache

Problem: Bring a range of memory that was just written out of the caches, so that a device that does not look into them sees it.

Search words: cache flush, clwb, clflush, dma, coherence

## Versions

- **A**: the old, ordered flush instruction (CLFLUSH) for each line of the range, then a fence
- **B** `mesa-179`: the flush instruction without order (CLFLUSHOPT) for each line, with one fence in front and one behind
- **C**: the same instruction with a fence after each line
- **D**: the instruction that writes a line back and may keep it in the cache (CLWB), then a fence. Not if the processor reads next what the device has written there.
- **E** `pcsx2-054`: the data is written past the cache in the first place, then a fence. Not if not all code that writes to the range can be changed.

## Go straight to

- hits: all lines of the range, or a tenth of them, were just written: **E** (`pcsx2-054`). Gain over A 1.46-5.1x, B 1.53-5.1x, C 5.6-461x, D 1.28-4.2x.
  - If not all code that writes to the range can be changed: **D**. Gain over A 1.05-1.58x, B 1.10-1.69x, C 4.4-114x.
    - If the processor reads next what the device has written there: **A**. Gain over B 0.99-1.32x, C 2.8-93x.
- hits: no line of the range is in the cache: **A**. Gain over B 0.98-1.11x, C 3.7-104x, D 1.00-1.11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `large-copy-on-threads` if no device is there and only a large copy is to be fast.
- Test at run time whether the processor has the newer instructions.
- On this Zen 4 processor the instruction without order was not faster than the ordered one. Other processors were not measured.
