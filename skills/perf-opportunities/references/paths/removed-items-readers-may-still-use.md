# Removed items readers may still use

Problem: A writer replaces items that readers use without a lock, and must know when no reader uses the old item any more, so that its memory can be used again.

Search words: epoch, reclamation, grace period, quiescent state, rcu

## Versions

- **A**: the writer waits after each replacement until every reader has reported that it holds nothing
- **B** `filament-067`: old items go into a queue, each with a number that rises; for each item at the front the reports of all readers are read. Not if there is no memory for old items that wait.
- **C** `filament-067` + `aeron-066`: the same queue, but the oldest report is remembered, and the readers are asked again only when it is too old for the item at the front. Not if there is no memory for old items that wait.
- **D** `filament-067`: the same queue; the reports are read once for a whole run of items. Not if there is no memory for old items that wait.
- **E** `filament-067`: the same, but the queue is worked off only when no free item is left. Not if there is no memory for old items that wait.
- **F** `crossbeam-012` + `filament-067`: old items are gathered in a bag of 32, which gets one number and goes into the queue as a whole. Not if there is no memory for old items that wait.

## Go straight to

- rate: readers report after a few dozen reads and do nothing else: **F** (`crossbeam-012` + `filament-067`). Gain over A 7.4-7.5x, B 1.71-4.9x, C 1.63-3.4x, D 1.61-3.5x, E 1.61-3.5x.
  - If there is no memory for old items that wait: **A**.
- rate: readers do microseconds of other work between two reports: **E** (`filament-067`). Gain over A 248-250x, B 1.00-1.01x, C 1.00x, D 1.00x, F 1.00x.
  - If there is no memory for old items that wait: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `elements-read-from-a-shared-list` if the question is how readers and a writer share data at all.
- Right only if a reader keeps no address from before its report. A reader that stops reporting stops all freeing: take a thread that sleeps out of the list first.
- The old item must be out of reach before its number is taken, and a reader must report with release order what the writer reads with acquire order. Only x86-64 was tested.
- The queue needs a limit. If the writer runs out of free items, B to F wait as A does.
- In F up to 31 items stay in the bag if the writer stops. Close the bag then, or when free items run out.
- The writer of the test replaced items without a pause. If it seldom does, only its own wait after a replacement is saved.
- In short batches the readers took somewhat longer with B to F than with A, because the writer replaced far more items in the same time.
- Not exactly the same result: within the moment at which an old item is free again: A frees it at once, the others let some wait.
