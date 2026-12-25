# Folder trees put into a target

Problem: Put many folder trees into one target folder.

Search words: reflink, copy-on-write, sendfile, hard link, copy file

## Versions

- **A**: each folder is made and listed, each file is opened, read and written
- **B** `libuv-088`: each folder is made and listed, each file is cloned with one call. Not if the file system cannot clone files.
- **C** `uv-111`: a whole folder is cloned with one call; only where the target folder exists already, each entry in it is handled. Not if the file system cannot clone a whole folder. Not if the file system cannot clone files.

## Go straight to

- use: most target folders do not exist yet (fewest calls): **C** (`uv-111`). Gain over A 24-40x, B 6.2-10x.
  - If the file system cannot clone a whole folder: **B** (`libuv-088`). Gain over A 3.8-3.9x.
    - If the file system cannot clone files: **A**.
- use: a copy of all folders is there already (fewest calls): **B** (`libuv-088`). Gain over A 3.6x, C 1.14x.
  - If the file system cannot clone files: **A**.

## Notes

- See the path `pass-file-on` if a single file is copied.
- See the path `many-small-files-put-into-a-tree` if the files are copied one by one, and each one must appear whole or not at all.
- Counted calls to the system, no times. A clone of a folder fails if the target exists.
- On some systems the clone of a file fails too if the target exists; it then needs one more call to remove the old file. The count leaves this out.
