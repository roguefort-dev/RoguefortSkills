# Many files checked for changes

Problem: Find out which files of a tree have changed, when size and time of each file are known from before.

Search words: stat, readdir, mtime, git status, fsmonitor

## Versions

- **A**: the system is asked for each file, one after the other
- **B** `snes9x-070`: 2 threads ask for the files. Needs several free threads.
- **C** `snes9x-070`: 4 threads ask for the files. Needs several free threads.
- **D** `snes9x-070`: 8 threads ask for the files. Needs several free threads.
- **E** `ppsspp-175`: each folder is listed once, and the list holds size and time of its files. Not if the system lists only names and kinds of files, not their sizes (Linux and most others except Windows).
- **F** `ppsspp-175` + `snes9x-070`: 4 threads list the folders. Not if the system lists only names and kinds of files, not their sizes (Linux and most others except Windows). Needs several free threads.
- **G** `git-168`: only the names that a watcher has reported are asked for. Not if nothing reports the changed names, or events may have been lost.

## Go straight to

- size: 2,000 files or more: **G** (`git-168`). Gain over A 73-827x, B 57-653x, C 42-459x, D 43-477x, E 4.2-46x, F 2.7-21x.
  - If nothing reports the changed names, or events may have been lost: **F** (`ppsspp-175` + `snes9x-070`). Gain over A 27-39x, B 20-31x, C 16-22x, D 16-23x, E 1.48-2.2x.
    - If the system lists only names and kinds of files, not their sizes (Linux and most others except Windows): **C** (`snes9x-070`). Gain over A 1.69-1.80x, B 1.28-1.48x, D 1.00-1.06x.
      - On one thread: **A**.
- size: about 100 files: **G** (`git-168`). Gain over A 27-28x, B 17-23x, C 17x, D 17-18x, E 1.48-1.53x, F 3.3-3.8x.
  - If nothing reports the changed names, or events may have been lost: **E** (`ppsspp-175`). Gain over A 18-19x, B 12-15x, C 11x, D 11-12x, F 2.2-2.5x.
    - If the system lists only names and kinds of files, not their sizes (Linux and most others except Windows): **C** (`snes9x-070`). Gain over A 1.61-1.63x, B 1.03-1.33x, D 1.02-1.07x.
      - On one thread: **A**.
- size: any; use: number of questions to the system (fewest questions): **G** (`git-168`). Gain over A 30-1000x, B 31-1001x, C 31-1001x, D 31-1001x, E 0.75-25x, F 0.75-25x. Slower than E in "120 files: questions to the system" (compiled for plain x86-64), F in "120 files: questions to the system" (compiled for plain x86-64).
  - If nothing reports the changed names, or events may have been lost: **E** (`ppsspp-175`). Gain over A 40x, B 40-41x, C 40-41x, D 40-41x, F 1.00x.
    - If the system lists only names and kinds of files, not their sizes (Linux and most others except Windows): **A**. Gain over B 1.00-1.02x, C 1.00-1.02x, D 1.00-1.02x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `facts-about-many-files` if size and kind are only read, not compared with those from before.
- Measured on Windows. There the list of a folder can hold an old size or time for a file that is still open or has several hard links, and it tells of a symbolic link itself: ask for such a file by its name.
- The cost of the watcher itself is not in these times. After lost events all files must be checked once.
