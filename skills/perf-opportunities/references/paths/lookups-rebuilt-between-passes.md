# Lookups rebuilt between passes

Problem: Run many passes over a list; each pass asks one or both of two lookups (uses of a value, entries of a block), and some passes change the list.

Search words: dirty flag, invalidation, use list

## Versions

- **A**: both lookups are built before every pass
- **B** `dolphin-222`: a lookup is built when a pass asks for it; one flag makes both old after any change
- **C**: a lookup is built when a pass asks for it; a change makes only the lookup old that it touches
- **D** `spirv-026`: the same, and a pass that changes the list also updates the lookup and declares that it is still right. Not if a pass cannot carry its change over into the lookup.
- **E** `spirv-026` + `bevy-033`: the same, but a pass that changes more than an eighth of the list drops the lookup. Not if a pass cannot carry its change over into the lookup.

## Go straight to

- size: any: **D** (`spirv-026`). Gain over A 2.6-23x, B 1.73-14x, C 1.15-8.4x, E 0.85-1.48x. Slower than E in "1000000 entries, most change 16 entries" (compiled with AVX-512).
  - If a pass cannot carry its change over into the lookup: **C**. Gain over A 1.91-8.8x, B 1.03-1.94x.

## Notes

- D and E are right only if every pass that changes the list tells the truth about both lookups. In a test build, build the lookup anew after each pass and compare.
