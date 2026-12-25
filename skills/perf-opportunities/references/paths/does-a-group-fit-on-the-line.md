# Does a group fit on the line

Problem: Print a document of nested groups; each group stays on one line if its whole width fits in the rest of the line.

Search words: pretty printer, wadler

## Versions

- **A**: at each question the widths of the parts of the group are added up, until they are too much
- **B** `embree-016`: each group stores its width while the document is made
- **C** `embree-016`: one walk over the finished document stores the width of each group, then it is printed
- **D** `postgresql-111`: the first question computes the width of a group and of all groups in it, and stores them

## Go straight to

- shape: groups nested hundreds deep, and lines so long that nothing is broken: **B** (`embree-016`). Gain over A 1.08-14x, C 1.04-1.16x, D 1.03-1.16x.
- shape: other documents: **B** (`embree-016`). Gain over A 0.94-1.36x, C 1.03-1.30x, D 1.03-1.25x.
- Anything else: **B** (`embree-016`), the best over all measured cases without special needs. Gain over A 0.94-14x.

## Notes

- See the path `facts-asked-again-after-each-edit` if the tree is edited between the questions.
- A stored width is wrong after a change inside of the group: change the document before the widths are stored.
- These widths count a possible line break as one blank. A break that is always made needs a width that never fits.
