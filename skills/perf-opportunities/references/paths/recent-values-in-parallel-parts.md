# Recent values in parallel parts

Problem: Code a long list of settings, where a setting costs less if a history of the settings before holds it; the list is cut into parts for several threads.

Search words: range coder

## Versions

- **A**: one thread goes through the whole list with one history
- **B**: each part starts with an empty history. Needs several free threads.
- **C** `lz4-057`: the history of a part is first filled from the settings just before it. Needs several free threads.
- **D** `astcenc-087`: the history of a part is first filled from settings picked at random inside the part. Needs several free threads. Not if a decoder has to rebuild the history before it knows the part.

## Go straight to

- use: time; rate: a look into the history or a miss costs about 100 ns or more: **B**. Gain over A 4.6-5.8x, C 1.00-1.24x, D 1.00-1.21x.
  - On one thread: **A**.
- use: time; rate: a setting costs about 10 ns; size: parts of 64 settings: **A**. Gain over B 0.98-1.90x, C 1.18-2.2x, D 0.99-1.93x.
- use: time; rate: a setting costs about 10 ns; size: parts of 512 settings or more: **B**. Gain over A 2.2-4.8x, C 1.00-1.05x, D 1.00-1.11x.
  - On one thread: **A**.
- use: coded size; size: parts of 64 settings (fewest bits): **A**. Gain over B 1.03-1.30x, C 1.00-1.07x, D 0.99-1.06x.
- use: coded size; size: parts of 512 settings or more (fewest bits): **A**. Gain over B 1.00-1.05x, C 1.00-1.01x, D 0.99-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Measured with 6 threads that wait for work without sleeping, each on a core of its own on one die, and 16 or 48 settings to fill a history.
- C can read settings that belong to another thread's part; this is safe as long as nobody changes the list.
- With C a decoder needs the end of the part before, so it cannot decode the parts independently of each other. With B it can, with D only if it gets the picked settings first.
- Not exactly the same result: within the size: each version starts its parts with another history, so the coded size differs a little; whoever decodes must build the same history.
