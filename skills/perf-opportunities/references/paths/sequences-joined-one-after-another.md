# Sequences joined one after another

Problem: Join sequences one after another, then go through the items of the result once.

Search words: concat, chain, iterator

## Versions

- **A**: each join makes a wrapper around the result before and the new part; an item passes through all wrappers
- **B** `dotnet-024`: each join makes a new flat list of the parts
- **C** `dotnet-024`: each join adds a node to a shared linked list of parts; the first reading turns it into an array of parts
- **D** `dotnet-024` + `re2-067`: each join appends the part to the one list of parts. Not if somebody else may still hold the result of an earlier join.
- **E** `capnp-013`: a linked list of parts with the total length; the first reading copies all items into one array
- **F**: each join copies all items into a new array

## Go straight to

- size: two parts: **A**. Gain over B 0.56-2.3x, C 0.56-2.0x, D 0.55-1.60x, E 0.68-2.9x, F 0.70-2.3x. Slower than B in "2 parts of about 1000, item by item" (compiled for plain x86-64), C in "2 parts of about 1000, item by item" (compiled for plain x86-64), D in "2 parts of about 1000, item by item" (compiled for plain x86-64), E in "2 parts of about 1000, item by item" (compiled for plain x86-64), F in "2 parts of about 1000, item by item" (compiled for plain x86-64).
- size: ten parts or more: **D** (`dotnet-024` + `re2-067`). Gain over A 1.19-528x, B 1.03-183x, C 1.01-8.9x, E 1.14-8.9x, F 1.41-12x.
  - If somebody else may still hold the result of an earlier join: **C** (`dotnet-024`). Gain over A 0.75-301x, B 1.01-21x, E 0.97-3.5x, F 0.97-9.0x. Slower than A in "10 parts of about 1, a function gets each item" (compiled with AVX-512).
- Anything else: **C** (`dotnet-024`), the best over all measured cases without special needs. Gain over A 0.49-301x. Slower than A in "2 parts of about 1, a function gets each item" (compiled with AVX-512).

## Notes

- E and F copy the items and need memory for all of them, so no part may be without an end; A to D read the parts where they lie. If a part changes between join and reading, the versions show different items.
- A calls itself once for each join: many thousands of joins can overflow the call stack.
