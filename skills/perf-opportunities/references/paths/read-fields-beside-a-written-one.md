# Read fields beside a written one

Problem: Many threads read a few fields of a structure while one thread writes another field of it all the time.

Search words: false sharing, cache line, alignment, hot field

## Versions

- **A**: all fields lie in one cache line
- **B** `haproxy-107` + `rocksdb-162`: the written field lies 128 bytes away from the fields that are read

## Go straight to

- size: any: **B** (`haproxy-107` + `rocksdb-162`). Gain over A 2.1-6.1x.

## Notes

- See the path `count-from-many-threads` if each thread writes a field of its own.
- See the path `ring-beside-words-of-another-thread` if the block is a ring of slots.
- Fields that are added later can bring the two groups together again. A test of the offsets at build time prevents it.
