# Small commit record behind its data

Problem: Make a group of blocks and a small record that names them safe on the disk, so that a crash leaves either the old or the new state.

Search words: journal, ext4, write-ahead log, atomic commit, barrier

## Versions

- **A**: the blocks are written and flushed; the record goes to a new file, which is flushed and renamed over the old one
- **B** `lmdb-051`: two fixed places for the record inside the file; the older one is overwritten, with a check sum and a version number, and the file is flushed a second time
- **C** `lmdb-052`: the same two places, but the record goes through a second handle that writes through; no second flush
- **D** `lmdb-052`: the record is written and not forced; the flush of the next commit carries it (a power cut can lose the last commit). Goes wrong for some inputs.
- **E** `lmdb-053`: two places, and both flushes leave out the metadata of the file

## Go straight to

- size: any: **C** (`lmdb-052`). Gain over A 1.50-2.3x, B 1.46-2.0x, D 0.86-0.99x, E 1.41-1.95x. Slower than D in "4 blocks per commit" (compiled for plain x86-64).

## Notes

- See the path `commit-several-parts` if all parts go to the end of a log and can be written together.
- See the path `durable-append` if each record stands for itself.
- The times are those of one drive, with 4 and with 64 blocks of 4 KB in each commit.
- B to E need a file that does not grow in the commit, and free places that the version before does not use. D must also leave the blocks of the version before that one alone, because the last record may not be on the disk yet.
- The data must be flushed before the record is written, in every version.
- On Windows the library's sync_data is the full flush; E calls NtFlushBuffersFileEx.
- After a power cut, by the order of the steps and not by a test: with B, C and E the last finished commit is there; a cut inside a commit leaves the version before or the new one, never a mixture. With A the version before can be there even after a finished commit, because the rename is not forced. With D the last finished commit can be lost; the one before it is there.
- All of this needs a flush that really empties the cache of the drive; C also needs a write-through that passes this cache.
