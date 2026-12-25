# Time shares of short sections

Problem: Find out which share of its time a thread spends in each of several short sections of its code.

Search words: profiler, rdtsc, sampling, instrumentation, metrics

## Versions

- **A**: the clock is read at the start and at the end of every section
- **B**: the clock is read once between two sections; this reading ends the one and starts the other
- **C** `jemalloc-152`: the clock is read only for every 16th section
- **D** `luajit-125`: a second thread wakes every half to one millisecond and raises a flag; the worker looks at it at the end of each section and counts the section if it is raised. Needs several free threads. Not if the shares must be right to better than some percent.
- **E** `cycles-097`: the worker stores the number of the section in a word when it begins and puts the old number back when it ends; a second thread wakes every half to one millisecond and counts what it reads there. Needs several free threads. Not if the shares must be right to better than some percent.

## Go straight to

- size: sections of about 250 ns; use: the time of the measuring counts: **C** (`jemalloc-152`). Gain over A 1.16x, B 1.07-1.08x, D 0.99x, E 0.99x.
- size: sections of about 25 ns (fewest % (sum of differences)): **E** (`cycles-097`). Gain over A 3.7-7.9x, B 4.6-9.6x, C 3.8-8.2x, D 1.77-1.89x.
  - On one thread: **A**. Gain over B 1.22-1.24x, C 1.03-1.04x.
- size: sections of about 250 ns or longer; use: the error of the shares counts (fewest % (sum of differences)): **A**. Gain over B 2.1-4.9x, C 0.73-7.5x, D 1.39-33x, E 1.32-36x. Slower than C in "sections of about 250 ns: error of the shares" (compiled for plain x86-64).

## Notes

- See the path `time-spent-in-short-work` if only the time of one kind of work is wanted.
- D and E give shares only, not the time of a single section. In 1.5 seconds their shares were off by 2 to 10 in 100 with every length of section; sections of 5 us timed by A, B or C by less than 1 in 100, and sections of 250 ns by up to 4 in 100.
- The clock of Windows steps in 100 ns. With sections of 25 ns the shares of A, B and C were off by 21 to 26 in 100, so none of them does the job there.
- Move the time between two samples a little at random. A fixed step can fall in line with a loop of the program. The same holds for every 16th section in C: choose a step that matches no pattern in the work.
- Nested sections work with E, because the old number is put back. The others were measured with sections side by side.
- Not exactly the same result: within the error of the shares, which was counted for each version.
