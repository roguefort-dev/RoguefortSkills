# Number of the parent process

Problem: Find the number of the process that started this one, on Windows.

Search words: toolhelp, getppid, ntquery, system call

## Versions

- **A**: a list of all processes is made and searched for this one
- **B** `libuv-071`: the system is asked about this process only

## Go straight to

- size: any: **B** (`libuv-071`). Gain over A 13525-15121x.

## Notes

- The parent may have ended, and its number may belong to another process by now.
