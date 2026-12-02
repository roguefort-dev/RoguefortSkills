# Finding duplicate technique cards

A technique library holds one card per distinct optimization technique. New cards mined from four DSP projects (liquid-dsp, Opus, VOLK, CMSIS-DSP) are about to be added. Your job is to find new cards that describe the same technique as another card, so they can be folded into one card that credits every project.

## Input

One bucket file, given in your task. It has one section per lens. Each section lists:

- NEW cards: `id | title | principle`. Ids start with `liquiddsp-`, `opus-`, `volk-` or `cmsisdsp-`.
- EXISTING library cards in the same lens: `id | title | first sentence of principle`.

Compare only within a section (a lens). Read the whole file before deciding.

## What counts as a duplicate

Two cards are duplicates when they describe the same technique: a reviewer who applied either card to a piece of code would look for the same code shape and propose the same change. The source project, the function it was applied to, and the wording do not matter.

They are NOT duplicates when one is a narrower or broader version of the other in a way that changes what the reviewer looks for or proposes; when they share a goal but differ in mechanism; or when they are merely related. "Unroll a reduction with several independent accumulators" and "Unroll a copy loop" are different cards. "Precompute a sine table" and "Precompute a window table at construction" are close enough to be the same card only if both principles amount to "compute once what depends only on fixed parameters and read it per sample".

When unsure, keep the cards separate. A wrong merge loses a technique; a missed merge only leaves two similar cards.

## Output

Write the output file named in your task with the Write tool. One line per duplicate you found, nothing else:

```
<new card id> = <canonical card id>  # <reason, under 15 words>
```

- The left side is always a NEW card id.
- The right side is the card it should be folded into: an EXISTING card id when an existing card covers it, otherwise another NEW card id.
- When several new cards are duplicates of each other and no existing card covers them, pick the one with the clearest, most general title as canonical and point the others at it.
- Never point a card at itself, and never create chains longer than one step when you can point directly at the final canonical card.
- New cards that have no duplicate are simply not listed.

If you find no duplicates at all, write a file containing the single line `none`.

Reply with only: how many new cards the bucket had, how many you folded into existing cards, and how many into other new cards.
