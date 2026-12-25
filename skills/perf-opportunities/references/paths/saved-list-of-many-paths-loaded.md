# Saved list of many paths loaded

Problem: Load a saved list of thousands of paths, each with 62 bytes of numbers and a digest; the file stores for each path only what differs from the one before.

Search words: prefix compression, git index, mmap

## Versions

- **A**: the checksum of the file is computed; each path is put together in a new buffer; an entry has an allocation of its own for each of its parts
- **B** `rocksdb-059`: the same, but one buffer keeps the last path: it is cut to the common beginning and gets the new end
- **C** `rocksdb-059` + `duckstation-121`: the same without the checksum. Not if the program has to notice a damaged file.
- **D** `rocksdb-059` + `duckstation-121` + `haproxy-055`: the same, and numbers, digest and path of an entry stand in one allocation. Not if the program has to notice a damaged file.
- **E** `rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079`: the same, and the entries are cut one after another out of a piece of memory whose size is guessed from the file. Not if the program has to notice a damaged file.
- **F** `rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079`: the same, but the pieces grow from 4 KB up to 1 MB. Not if the program has to notice a damaged file.
- **G** `rocksdb-059` + `duckstation-121` + `duckstation-242`: the entries have one size and stand in an array; all paths stand in one buffer, and an entry holds the start of its path. Not if the program has to notice a damaged file.
- **H** `rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079` + `duckdb-144`: two threads take pieces of the file that begin with a full path; each piece has memory of its own. Not if the program has to notice a damaged file. Needs several free threads. Not if the file has no places where a path is stored in full.
- **I** `rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079` + `duckdb-144`: the same with four threads. Not if the program has to notice a damaged file. Needs several free threads. Not if the file has no places where a path is stored in full.
- **J** `rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079` + `duckdb-144`: the same with eight threads. Not if the program has to notice a damaged file. Needs several free threads. Not if the file has no places where a path is stored in full.
- **K** `sqlite-058` + `duckstation-121`: the file holds all paths in full and a list of their places; nothing is taken apart, an entry is read where it lies. Not if the format of the file is given, or if the file may not become larger. Not if the program has to notice a damaged file.

## Go straight to

- size: about a thousand paths; use: few entries are read: **K** (`sqlite-058` + `duckstation-121`). Gain over A 6772-6916x, B 4098-4474x, C 1932-2142x, D 635-670x, E 180-187x, F 185-195x, G 145-152x.
  - If the format of the file is given, or if the file may not become larger: **G** (`rocksdb-059` + `duckstation-121` + `duckstation-242`). Gain over A 45-47x, B 27-31x, C 13-14x, D 4.4x, E 1.23-1.24x, F 1.27-1.28x.
    - If the program has to notice a damaged file: **B** (`rocksdb-059`). Gain over A 1.51-1.69x.
- size: about a thousand paths; use: every entry is read once: **K** (`sqlite-058` + `duckstation-121`). Gain over A 130-140x, B 79-93x, C 41x, D 14x, E 4.7x, F 4.8x, G 3.9-4.0x.
  - If the format of the file is given, or if the file may not become larger: **G** (`rocksdb-059` + `duckstation-121` + `duckstation-242`). Gain over A 33-36x, B 20-24x, C 10x, D 3.6x, E 1.18-1.19x, F 1.21x.
    - If the program has to notice a damaged file: **B** (`rocksdb-059`). Gain over A 1.51-1.63x.
- size: 20,000 paths or more; use: few entries are read: **K** (`sqlite-058` + `duckstation-121`). Gain over A 2905-10517x, B 1837-7276x, C 1143-3077x, D 448-989x, E 143-544x, F 160-464x, G 135-429x, H 71-191x, I 36-109x, J 34-93x.
  - If the format of the file is given, or if the file may not become larger: **J** (`rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079` + `duckdb-144`). Gain over A 86-118x, B 54-82x, C 33-34x, D 11-13x, E 4.2-6.1x, F 4.7-5.2x, G 4.0-4.8x, H 1.91-2.1x, I 1.08-1.23x.
    - If the program has to notice a damaged file: **B** (`rocksdb-059`). Gain over A 1.45-1.63x.
- size: 20,000 paths or more; use: every entry is read once: **K** (`sqlite-058` + `duckstation-121`). Gain over A 137-167x, B 83-112x, C 44-64x, D 15-27x, E 8.6-8.7x, F 7.5-9.8x, G 7.0-8.5x, H 3.5-4.2x, I 2.4-2.9x, J 2.4-2.7x.
  - If the format of the file is given, or if the file may not become larger: **J** (`rocksdb-059` + `duckstation-121` + `haproxy-055` + `duckdb-079` + `duckdb-144`). Gain over A 54-62x, B 33-42x, C 17-24x, D 6.1-9.9x, E 3.2-3.6x, F 3.0-3.6x, G 2.8-3.2x, H 1.40-1.54x, I 0.95-1.06x.
    - If the program has to notice a damaged file: **B** (`rocksdb-059`). Gain over A 1.48-1.65x.
- use: the memory counts (fewest bytes an entry): **K** (`sqlite-058` + `duckstation-121`). Gain over A 47-50x, B 45-48x, C 45-48x, D 30-33x, E 34x, F 33-41x, G 30x.
  - If the format of the file is given, or if the file may not become larger: **G** (`rocksdb-059` + `duckstation-121` + `duckstation-242`). Gain over A 1.58-1.66x, B 1.50-1.59x, C 1.50-1.59x, D 1.00-1.10x, E 1.13x, F 1.09-1.38x.
    - If the program has to notice a damaged file: **B** (`rocksdb-059`). Gain over A 1.04-1.05x.
- Anything else: **B** (`rocksdb-059`), the best over all measured cases without special needs. Gain over A 1.45-1.69x.

## Notes

- See the path `dictionary-with-shared-endings` if the list has to be small in memory and is only searched.
- See the path `entries-of-a-saved-table` if the entries have fixed parts only.
- The memory of K is only its list of places; the file has to stay in memory as well.
- Without the checksum the reader must still test every length, or a damaged file makes it read past the end.
- The time holds freeing the list. The file was in memory already, and the threads were awake.
- The checksum was SHA-1 without the instructions of the processor for it. With them, or with a faster checksum, the safety costs far less.
