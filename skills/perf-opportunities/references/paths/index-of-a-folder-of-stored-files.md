# Index of a folder of stored files

Problem: Tell which stored files belong to a key, when the names on the disk hold the key.

Search words: directory, manifest

## Versions

- **A**: the listing of one flat folder with the files of all keys is read into a map at the start
- **B** `dolphin-053`: the same listing, but read only when the first key is asked for
- **C** `uv-039`: a folder for each key; it is listed when its key is asked for, and the answer is remembered. Needs a storage order of its own.
- **D**: a folder for each key, all of them listed at the start. Needs a storage order of its own.
- **E**: one file that holds all names, read into a map at the start. Not if several programs add files without a lock.

## Go straight to

- rate: a run often asks for no key at all: **B** (`dolphin-053`). Gain over A 842808-889133x, C 1.87-2.0x, D 10619863-11467252x, E 199897-220271x.
- rate: about one key in 1,000 is asked for: **C** (`uv-039`). Gain over A 70-72x, B 69-71x, D 936-951x, E 17-18x.
  - If the storage order is given: **E**. Gain over A 4.1x, B 4.0x.
    - If several programs add files without a lock: **A**. Gain over B 0.98x.
- rate: about one key in 50 is asked for: **E**. Gain over A 4.1-4.2x, B 3.9-4.0x, C 1.09-1.12x, D 53-54x.
  - If several programs add files without a lock: **C** (`uv-039`). Gain over A 3.7-3.8x, B 3.6x, D 48-49x.
    - If the storage order is given: **A**. Gain over B 0.96x.
- rate: a third of the keys or all of them are asked for: **E**. Gain over A 3.8-4.1x, B 3.5-3.9x, C 15-50x, D 47-60x.
  - If several programs add files without a lock: **A**. Gain over B 0.93-1.02x, C 3.9-13x, D 13-14x.
- Anything else: **B** (`dolphin-053`), the best over all measured cases without special needs. Gain over A 0.99-889133x.

## Notes

- See the path `sizes-of-all-files-of-a-cache` if the sizes of all files are wanted at the start.
- The timings are for listings that the system has in memory. From a cold disk each folder more costs a wait.
- The file of E must change with every file that is added or removed. Files that were added after the start are not seen by A, D and E.
- The versions agree only if no file is added or removed while the program runs.
- The files of one key can come in another order in each version. Sort them if the order matters.
