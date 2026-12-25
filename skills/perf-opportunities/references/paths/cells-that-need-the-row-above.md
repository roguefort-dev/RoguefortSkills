# Cells that need the row above

Problem: Work through a grid in which each cell needs its left, upper and upper right neighbour, with several threads.

Search words: wavefront, thread pool, diagonal, encoder

## Versions

- **A**: one thread, row by row
- **B**: the cells that do not depend on each other form a wave; all threads wait for each other after each wave. Needs several free threads.
- **C** `ffmpeg-227`: a counter of open neighbours for each cell; the thread that finishes the last one goes on with the free cell itself and puts a second one into a queue. Needs several free threads.
- **D** `ffmpeg-227`: the same counters, but every free cell goes through the queue. Needs several free threads.
- **E** `ffmpeg-209`: each thread takes a whole row and stays two cells behind the row above. Needs several free threads.

## Go straight to

- threads: 1: **A**. Gain over B 0.97-1.00x, C 1.00-1.02x, D 0.98-1.03x, E 0.99-1.03x.
- threads: 8; size: a cell takes about 1 us: **E** (`ffmpeg-209`). Gain over B 1.14-1.88x, C 0.94-1.21x, D 1.31-1.60x.
- threads: 4, or 8 with cells of about 10 us: **C** (`ffmpeg-227`). Gain over B 1.00-1.67x, D 0.97-1.44x, E 0.98-1.16x.

## Notes

- The threads here spin while they wait and give way after a while. Waiting on a lock costs more than a cell of 1 us.
- E needs one number for the progress of each row; C and D need a counter for each cell and a queue with room for all cells.
