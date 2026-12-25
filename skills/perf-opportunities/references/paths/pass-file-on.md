# Pass file on

Problem: Copy a file to another place on the same disk.

Search words: reflink, copy_file_range, sendfile, copy-on-write, clone

## Versions

- **A**: read and write with a buffer of 8 KB
- **B**: with a buffer of 64 KB
- **C**: with a buffer of 1 MB
- **D** `libuv-088`: one call of the system copies the file
- **E** `rocksdb-018`: the file gets a second name; nothing is copied. Not if the copy will be changed on its own later, or lies on another volume.

## Go straight to

- size: about 4 KB: **A**. Gain over B 0.99-1.00x, C 1.03x, D 1.37-1.44x, E 2.4x.
- size: about 256 KB: **C**. Gain over A 1.53-1.55x, B 1.16-1.17x, D 1.30-1.36x, E 2.0-2.1x.
- size: 16 MB or more: **E** (`rocksdb-018`). Gain over A 19-345x, B 7.5-156x, C 5.8-105x, D 4.8-73x.
  - If the copy will be changed on its own later, or lies on another volume: **D** (`libuv-088`). Gain over A 4.0-4.7x, B 1.57-2.2x, C 1.22-1.45x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.97-3.4x.

## Notes

- See the path `file-sent-over-a-connection` if the file goes to a connection.
- See the path `many-small-files-put-into-a-tree` if there are hundreds of small files.
- See the path `folder-trees-put-into-a-target` if whole folders with many files are copied.
- Measured on Windows with files that lie in the cache of the system.
- A change in place shows under both names; only a file that is never changed, or replaced as a whole, may be shared.
- Nothing was forced to the disk. The call of the system may also copy rights and other properties of the file, which reading and writing do not.
