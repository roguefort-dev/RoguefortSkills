# Commands with something to release

Problem: Go over a list of commands and release what they own, although only a few kinds own anything.

Search words: function pointer, indirect call, virtual call, destructor

## Versions

- **A**: a table of functions for each kind; kinds that own nothing have an empty function, which is called
- **B** `curl-117`: one table for the release, indexed by the kind; the slot of a kind that owns nothing is empty and is tested
- **C** `mesen2-123`: a flag in the command itself, set when it is recorded, says whether the release must be called

## Go straight to

- size: any; hits: about one kind in eight owns something: **C** (`mesen2-123`). Gain over A 2.1-4.1x, B 0.63-1.51x. Slower than B in "100000 commands, one kind in eight to release, ns per command" (compiled with AVX-512).

## Notes

- See the path `commands-recorded-and-played` for how the commands are stored.
- The flag must be right for every new kind: compute it from the table and do not set it by hand.
