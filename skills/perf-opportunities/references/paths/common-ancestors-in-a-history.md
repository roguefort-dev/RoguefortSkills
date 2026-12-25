# Common ancestors in a history

Problem: Find the latest common ancestors of two versions in a history with branches and merges.

Search words: merge base, dag, priority queue, git

## Versions

- **A**: all versions behind the one are collected in a set, then all behind the other; common ones without a common child are kept
- **B**: two marks spread from both sides, newest version first; the waiting versions stand in a sorted linked list, which is searched in each round for one that can still matter
- **C** `sqlite-050`: the same, but counters say how many waiting versions still matter
- **D** `sqlite-050` + `ffmpeg-005`: the counters, and a binary heap in place of the sorted list
- **E** `sqlite-050` + `ffmpeg-005` + `git-018`: the same, and it stops as soon as no common version waits any more and one of the two sides has no waiting version of its own
- **F** `sqlite-050` + `ffmpeg-005` + `git-018`: the same, with the marks in an array beside the versions, cleared by a list of the touched ones; before they were in a hash map
- **G** `sqlite-050` + `ffmpeg-005` + `git-018` + `meshopt-013` + `luajit-020`: the marks carry the number of the question, so nothing is cleared
- **H** `sqlite-050` + `git-018` + `meshopt-013` + `luajit-020`: numbered marks and the early stop, but with the sorted linked list
- **I** `sqlite-050` + `ffmpeg-005` + `git-018` + `meshopt-013` + `luajit-020` + `rocksdb-006`: numbered marks and a heap in which the first parent takes the place of the version just taken out
- **J** `sqlite-050` + `ffmpeg-005` + `git-018` + `meshopt-013` + `luajit-020` + `rocksdb-006` + `git-020`: the same, ordered by a stored level (one more than the largest of the parents) and not by date

## Go straight to

- size: any: **I** (`sqlite-050` + `ffmpeg-005` + `git-018` + `meshopt-013` + `luajit-020` + `rocksdb-006`). Gain over A 9.5-770x, B 3.7-9.1x, C 2.3-3.8x, D 2.4-4.0x, E 2.0-2.4x, F 1.13-1.21x, G 1.23-2.1x, H 1.13-1.39x, J 0.99-1.04x.

## Notes

- See the path `items-reached-from-roots` if only one mark is needed: is a node reached from the roots or not.
- All versions but A need an order in which every version comes before its parents: a stored date that is raised above those of the parents, or a stored level. With plain dates, a few of which are wrong, the answer can be wrong.
- The marks beside the versions take one place for each version of the whole history and belong to one question at a time: each thread needs its own array.
- Clear the numbered marks when the number is about to wrap around.
