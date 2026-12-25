# Parallel loop hand out

Problem: Cut a loop over an array into pieces and hand them to threads that run already.

Search words: fork-join, work sharing, dynamic scheduling

## Versions

- **A**: a closure on the heap for each piece, sent through a channel
- **B** `ppsspp-073` + `ffmpeg-211`: the body is passed once by reference; threads take ranges of numbers from one shared counter

## Go straight to

- size: pieces of about 1,000 cheap items or fewer (fewest us for the whole loop): **B** (`ppsspp-073` + `ffmpeg-211`). Gain over A 1.30-10x.
- size: pieces of about 16,000 cheap items or more (fewest us for the whole loop): **B** (`ppsspp-073` + `ffmpeg-211`). Gain over A 1.01-1.02x.

## Notes

- See the path `launch-a-group-and-wait` if the tasks are different and not pieces of one loop.
- See the path `blocks-of-uneven-size-as-tasks` if the question is how large the pieces should be.
- See the path `threads-for-a-small-job` if the question is whether a loop is worth more than one thread.
- The caller must wait until all threads are done with the body, also after an error.
- With pieces of 16,000 items or more both ways take nearly the same time: there the change is not worth the work.
- The threads looked for work without going to sleep. Waking threads costs time in both ways and is not measured.
