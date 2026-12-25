# Id in one of many packs

Problem: Find in which of many immutable files an id stands; each file has a sorted list of its ids.

## Versions

- **A**: the lists of all files are searched in a fixed order
- **B** `varnish-018`: the file of the last answer is searched first, then the others
- **C** `varnish-018`: the file of the last answer is moved to the front of the order
- **D** `varnish-018` + `dolphin-023` + `rocksdb-105`: the file of the last answer first, and a small table of ids that were not found
- **E** `tigerbeetle-067`: a small filter for each file says "surely not here" before its list is searched
- **F** `sqlite-048`: lists are joined until each is at least twice as large as all smaller ones together; the few that are left are searched in turn
- **G** `dragonfly-013` + `nginx-009`: one sorted list over all files with the number of the file, and a table by the first byte in front. Not if files come and go too often to join their lists each time.
- **H** `dragonfly-013` + `nginx-009` + `dolphin-023`: the same, and a small table of ids that were not found. Not if files come and go too often to join their lists each time.
- **I** `dragonfly-013` + `nginx-009` + `dolphin-023` + `rocksdb-105`: the same, and the small table keeps found ids too. Not if files come and go too often to join their lists each time.
- **J** `dragonfly-013` + `nginx-009` + `ppsspp-214`: one list, and only the very last answer is kept. Not if files come and go too often to join their lists each time.
- **K** `dragonfly-013` + `nginx-009` + `tigerbeetle-067`: one list, and one small filter over all ids in front of it. Not if files come and go too often to join their lists each time.

## Go straight to

- order: many questions in a row are for the same file: **C** (`varnish-018`). Gain over A 2.5-67x, B 1.00-1.06x, D 1.01-1.10x, E 1.13-7.6x, F 1.15-2.0x, G 1.14-1.98x, H 1.15-2.0x, I 1.16-1.96x, J 1.13-1.96x, K 1.16-2.1x.
- order: questions go to all files: **G** (`dragonfly-013` + `nginx-009`). Gain over A 2.2-33x, B 1.74-34x, C 1.54-27x, D 1.81-33x, E 0.84-3.8x, F 1.01-1.17x, H 0.82-1.03x, I 0.85-1.04x, J 0.81-1.01x, K 0.88-1.06x. Slower than E in "5 files, questions from all files" (compiled for plain x86-64), H in "5 files, questions from all files" (compiled for plain x86-64), I in "5 files, questions from all files" (compiled for plain x86-64), J in "5 files, questions from all files" (compiled for plain x86-64), K in "5 files, questions from all files" (compiled for plain x86-64).
  - If files come and go too often to join their lists each time: **F** (`sqlite-048`). Gain over A 1.86-32x, B 1.49-32x, C 1.32-26x, D 1.55-32x, E 0.72-3.6x. Slower than E in "5 files, questions from all files" (compiled for plain x86-64).
- hits: more than half of the ids do not exist; size: about five files:
  - Compiled for plain x86-64: **E** (`tigerbeetle-067`). Gain over A 5.9x, B 5.4x, C 5.0x, D 2.7x, F 2.5x, G 1.90x, H 1.21x, I 1.33x, J 1.83x, K 1.01x.
  - Compiled with AVX-512 allowed: **K** (`dragonfly-013` + `nginx-009` + `tigerbeetle-067`). Gain over A 5.6x, B 5.8x, C 5.6x, D 2.9x, E 1.21x, F 2.6x, G 2.0x, H 1.28x, I 1.51x, J 1.98x.
    - If files come and go too often to join their lists each time: **E** (`tigerbeetle-067`). Gain over A 4.6x, B 4.8x, C 4.6x, D 2.4x, F 2.1x.
- hits: more than half of the ids do not exist; size: 50 files and more: **K** (`dragonfly-013` + `nginx-009` + `tigerbeetle-067`). Gain over A 24-99x, B 25-108x, C 23-110x, D 11-48x, E 2.2-14x, F 1.92-3.0x, G 1.89-2.9x, H 1.20-1.33x, I 1.42-1.52x, J 1.83-2.0x.
  - If files come and go too often to join their lists each time: **F** (`sqlite-048`). Gain over A 12-49x, B 13-52x, C 12-51x, D 5.7-23x, E 1.07-5.3x.
- Anything else: **F** (`sqlite-048`), the best over all measured cases without special needs.

## Notes

- See the path `sorted-id-lists-joined-into-one` for the way to make the one list.
- See the path `one-key-against-many-filters` if only the filters in front of the files are asked.
- The lists of all versions have a table by the first byte in front of them.
- Remembered failures must be dropped when a file is added, and remembered answers when a file goes away.
- The table by the first byte helps because digests are spread evenly.
- The filter in E and K also helps when each absent id is new; the table of failures in D, H and I helps only if an absent id is asked again.
- Not exactly the same result: within which file is named, if an id stands in several of them.
