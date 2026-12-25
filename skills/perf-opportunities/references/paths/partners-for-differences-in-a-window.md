# Partners for differences in a window

Problem: Store many versions of many files as differences: find for each object another one from which its difference is short.

Search words: delta compression, similarity, git, name hash

## Versions

- **A**: every object is tried with every larger one
- **B**: the objects in the order of storing, each tried with the 10 before it
- **C** `git-005`: sorted by size only, a window of 10
- **D** `git-005`: sorted by the end of the file name and then by size, a window of 10
- **E** `git-005`: the same with a window of 50
- **F** `git-005`: grouped by the whole path, a window of 10
- **G** `git-005` + `git-002`: sorted by name and size, a window of 10; a partner with a long chain must give a shorter difference
- **H** `git-005` + `redis-038`: sorted by name and size, a window of 10; partners whose size alone rules them out are not tried
- **I** `git-005` + `redis-038`: the same on 4 threads, the list cut into 4 equal parts. Needs several free threads.
- **J** `git-005` + `redis-038`: the same, but parts end where the file name changes. Needs several free threads.
- **K** `git-005` + `redis-038` + `tokio-011`: the same with 16 parts, which free threads take one by one. Needs several free threads.

## Go straight to

- use: the time counts: **K** (`git-005` + `redis-038` + `tokio-011`). Gain over A 56-113x, B 6.0-13x, C 3.3-9.3x, D 3.3-7.9x, E 24-50x, F 3.3-9.0x, G 3.3-8.0x, H 2.7-4.5x, I 1.07-1.39x, J 1.17-1.29x.
  - On one thread: **H** (`git-005` + `redis-038`). Gain over A 21-25x, B 2.2-2.9x, C 1.24-2.1x, D 1.21-1.76x, E 8.8-11x, F 1.22-2.0x, G 1.21-1.77x.
- use: only the size of the result counts (fewest % of the texts): **A**. Gain over B 5.1-5.3x, C 1.18-1.23x, D 1.04-1.11x, E 1.00-1.01x, F 1.05-1.30x, G 1.06-1.11x, H 1.04-1.11x, I 1.11-1.32x, J 1.04-1.11x, K 1.05-1.13x.

## Notes

- Never use the order of storing: its result is several times as large.
- A larger window finds more partners and takes longer; a window of 50 comes close to trying all pairs. The time for all pairs grows with the square of the number of objects, and only 240 were measured.
- At the start of each part the window is empty. Cut where the file name changes, so that little is lost.
- Not exactly the same result: within the size of the result: a window misses some partners.
