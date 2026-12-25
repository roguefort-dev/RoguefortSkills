# Rewrite a list until nothing changes

Problem: Apply simplifications to a list of instructions until none of them applies any more.

Search words: worklist, peephole, fixpoint, combiner

## Versions

- **A**: after each change the scan starts again at the first instruction
- **B** `ispc-003`: the scan goes on after a change; passes are repeated until one of them changes nothing
- **C** `ispc-003`: the same, but each pass runs from the last instruction to the first
- **D** `ffmpeg-022`: one pass with a worklist: after a change the instruction before it is looked at again
- **E** `ispc-003`: one single pass; each instruction is simplified until nothing applies to it. Not if a change can make an earlier instruction simplifiable.

## Go straight to

- rate: few or many changes that do not touch other instructions: **E** (`ispc-003`). Gain over A 1.79-89x, B 1.23-2.7x, C 1.41-2.7x, D 1.08-1.78x.
  - If a change can make an earlier instruction simplifiable: **D** (`ffmpeg-022`). Gain over A 1.13-77x, B 1.07-1.52x, C 1.15-1.91x.
- shape: a change often makes the instruction before it simplifiable: **D** (`ffmpeg-022`). Gain over A 12-98x, B 9.0-12x, C 1.55-1.78x.
- Anything else: **D** (`ffmpeg-022`), the best over all measured cases without special needs. Gain over A 1.13-98x.

## Notes

- See the path `nodes-visited-until-stable` if the values of the nodes of a graph change.
- See the path `passes-repeated-until-nothing-changes` if several different passes run in rounds.
- D must put every instruction on the list that a change can affect. Here that is only the one before; with uses far away it needs a list of users.
- Rules that undo each other never end in any version. Limit the number of rounds.
- The time holds a copy of the list, which is the same for all.
- Not exactly the same result: within what the rules allow: the lists are equal if the rules lead to the same end in any order.
