# Stamps for a whole column

Problem: Change every element of a column and note a change stamp for each one.

Search words: change detection, ecs, iterator, component

## Versions

- **A**: a loop asks for one element after the other through a function that is not inlined
- **B**: one loop with an index over the columns, in the same function
- **C** `bevy-079`: one loop changes the whole column, and the stamps are filled afterwards

## Go straight to

- size: any: **B**. Gain over A 2.2-9.2x, C 0.94-1.06x.

## Notes

- See the path `flags-set-back-in-each-round` if every element only gets its default.
- See the path `sum-of-floats` if the column is only added up.
- The gain is the call that is left out: B and C become the same loop of vectors.
- A container that runs the loop itself and hands each element to an inlined body (`hashbrown-034`) becomes that loop, too.
