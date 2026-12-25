# Best step of one parameter

Problem: Find the best of 64 steps of one parameter, where the cost of a step needs a loop over all samples.

Search words: golden section, grid search

## Versions

- **A**: the cost of all 64 steps
- **B**: every 2nd step. Not exact. Not if the cost can have several valleys.
- **C**: every 4th step. Not if the result may not be clearly worse than the best one. Not exact. Not if the cost can have several valleys.
- **D** `soundtouch-001`: every 8th step, then the seven steps on both sides of the best one. Not if the cost can have several valleys.
- **E** `liquiddsp-009`: a parabola through three steps shows the next step to try, until nothing changes. Not if the cost can have several valleys.
- **F** `x264-011`: a guess from the spread of both signals, then four steps on both sides. Not if the result may not be clearly worse than the best one. Not exact. Not if the cost can have several valleys.
- **G** `x264-007`: two steps are tried, then all steps in the better half. Not exact. Not if the cost can have several valleys.
- **H** `ffmpeg-002`: the step comes from a formula (least squares), its cost is computed once. Not if the result may not be clearly worse than the best one. Not exact. Not if the cost can have several valleys.

## Go straight to

- shape: the cost has one valley: **H** (`ffmpeg-002`). Gain over A 5.6-8.9x, B 2.9-4.5x, C 1.49-2.3x, D 2.0-3.1x, E 1.54-1.61x, F 2.6-2.9x, G 3.2-4.7x.
  - If the result may not be clearly worse than the best one: **E** (`liquiddsp-009`). Gain over A 3.6-5.5x, B 1.86-2.8x, D 1.30-1.90x, G 2.0-2.9x.
    - If the cost can have several valleys: **A**.

## Notes

- See the path `best-step-with-eight-at-once` if you can compute the cost of eight steps in one pass.
- The formula (H) and the guess (F) are thrown off by a few samples that do not fit: with such samples check their loss on your own data.
- The formula (H) is the one for the sum of squared errors. Another kind of cost needs a formula of its own, or has none.
- Not exactly the same result: within the loss: A tries all; D and E found the same with a cost that has one valley; the others can end beside the best.
