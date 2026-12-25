# Passes repeated until nothing changes

Problem: Run a list of passes over a program again and again until none of them finds anything to change.

Search words: fixpoint, dirty, worklist, optimizer, pass manager

## Versions

- **A**: all passes run in rounds, until a whole round has changed nothing
- **B** `mesa-128`: the rounds end when the turn comes to the pass that made the last change
- **C** `ffmpeg-022`: a pass runs again only after a change by a pass that can make work for it. Not if nobody can say which pass makes work for which.

## Go straight to

- order: a pass that nearly always finds something stands last: **C** (`ffmpeg-022`). Gain over A 1.08-1.19x, B 1.06-1.17x.
  - If nobody can say which pass makes work for which: **A**. Gain over B 0.96-0.99x.
- order: a pass that nearly always finds something stands first: **C** (`ffmpeg-022`). Gain over A 1.14-1.47x, B 1.09-1.23x.
  - If nobody can say which pass makes work for which: **B** (`mesa-128`). Gain over A 0.95-1.20x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `answers-spread-until-nothing-changes` if values and not passes wait for a change.
- See the path `unused-items-in-chains` if the only pass is the removal of unused items.
- See the path `nodes-visited-until-stable` if single nodes wait for another visit.
- See the path `facts-spread-over-a-flow-graph` if one analysis goes over the nodes of a graph until its facts are stable.
- See the path `rewrite-a-list-until-nothing-changes` if a single kind of step simplifies instructions, and each change starts the scan again.
- The table must not lack an entry, or work is left undone. In a test build, run one full round at the end and check that it changes nothing.
- Ending at the last change is right only if a second run of the same pass would find nothing. The table needs the same, or an entry from the pass to itself.
- Two passes that undo each other run for ever in every version: set a limit to the rounds.
