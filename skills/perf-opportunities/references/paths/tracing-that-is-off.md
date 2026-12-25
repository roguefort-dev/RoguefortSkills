# Tracing that is off

Problem: Leave trace points in code that runs often, although tracing is switched off nearly all the time.

Search words: tracepoint, static key, nop, logging, log level

## Versions

- **A**: each trace point makes its text and hands it to the tracer, which throws it away when tracing is off
- **B** `duckdb-154` + `haproxy-175`: one flag is tested first; the text is made only when it is set
- **C**: one flag behind a lock for readers is tested; if it is set, the numbers go into a ring in memory. Not if a trace point must write its text at once.
- **D** `seastar-155`: one flag is tested with a plain load; if it is set, a function that is not made inline writes the numbers into the ring. Not if a trace point must write its text at once.
- **E** `haproxy-174` + `seastar-155`: the same, but each trace point has a bit of its own in a common word. Not if a trace point must write its text at once.
- **F** `abseil-029` + `seastar-155`: the same, but each trace point has a level of its own, which is filled in at its first visit. Not if a trace point must write its text at once.
- **G**: each trace point calls a function through a pointer; when tracing is off the function is empty. Not if a trace point must write its text at once.
- **H** `tigerbeetle-160`: the trace points are left out when the program is built. Not if tracing must be switched on without a new build.

## Go straight to

- hits: tracing is off nearly all the time: **H** (`tigerbeetle-160`). Gain over A 100-563x, B 0.99-1.89x, C 2.5-13x, D 0.99-1.57x, E 1.00-1.57x, F 1.00-1.56x, G 1.01-4.6x.
  - If tracing must be switched on without a new build: **D** (`seastar-155`). Gain over A 100-359x, B 1.00-1.27x, C 2.5-8.8x, E 1.00-1.01x, F 1.00-1.01x, G 1.02-3.0x.
    - If a trace point must write its text at once: **B** (`duckdb-154` + `haproxy-175`). Gain over A 100-297x.

## Notes

- See the path `trace-hook-in-translated-code` for code that a translator makes at run time.
- D, E and F took the same time when tracing was off. Choose by what you want to switch: all points at once, some of 64 points, or a level for each point.
- While tracing was on, a request with the versions that write numbers took about a hundredth of the time of A and B, which make a text.
- One thread was measured. With many threads a lock for readers makes them share a cache line at every trace point.
- The numbers in the ring become text when somebody reads them. Keep the text of each place in the program.
- Not exactly the same result: within what is recorded: the text itself, or a number for the place and two values.
