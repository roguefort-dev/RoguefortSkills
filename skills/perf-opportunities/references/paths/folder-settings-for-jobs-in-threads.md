# Folder settings for jobs in threads

Problem: Threads take jobs for many files, sorted by folder; each job needs the settings of its folder, which take time to work out.

Search words: chunk size, directory, work stealing

## Versions

- **A**: jobs are taken one at a time from a shared counter; each thread keeps the settings of the folder it asked last
- **B**: the settings are looked up in sorted order before the threads start
- **C** `esbuild-019`: each thread keeps a table with the settings of all folders it has seen
- **D** `esbuild-019`: one table for all threads; the place of each folder is filled once
- **E** `kfr-049`: each thread gets one range of the sorted list and keeps the last folder. Not if the jobs take very different times.

## Go straight to

- use: a job takes less time than the settings of a folder: **E** (`kfr-049`). Gain over A 1.17-1.84x, B 1.19-1.78x, C 1.18-1.70x, D 1.22-1.83x.
  - If the jobs take very different times: **A**. Gain over B 0.90-1.10x, C 0.92-1.01x, D 0.99-1.07x.
- use: a job takes several times as long as the settings of a folder: **A**. Gain over B 0.99-1.01x, C 0.97-1.02x, D 0.92-1.00x, E 0.91-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Measured with 4 threads, started for each run. All files are known before.
