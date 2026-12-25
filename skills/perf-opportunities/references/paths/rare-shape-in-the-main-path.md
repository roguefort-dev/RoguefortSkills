# Rare shape in the main path

Problem: A kernel rotates pairs of numbers by an angle for each row; usually four packed rows share one angle, but for a rare shape each has its own.

Search words: rotary embedding, rope, pipeline variant, uber shader

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: cosine and sine are vectors of four for every shape; a test decides how they are filled, then one formula follows
- **B** `haproxy-088`: the test leads to a block of its own for the rare shape, and the usual shape uses single numbers
- **C** `ppsspp-016`: a pipeline for each shape, and the host chooses

## Go straight to

- size: any: **A**. Gain over B 0.99-1.01x, C 1.00-1.01x.

## Notes

- See the path `both-sides-of-a-branch-load-the-same` if both sides of a test do nearly the same.
- See the path `blocks-beyond-the-edge-of-a-picture` if the rare case is a block at the edge.
- The shape was the same for all lanes of a dispatch. On this device no version gained anything; another driver was reported to lose time with A.
