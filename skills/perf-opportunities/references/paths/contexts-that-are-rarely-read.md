# Contexts that are rarely read

Problem: Give each nested call a context that depends on all its callers, although hardly any call reads it.

Search words: per-thread, tls, linked list

## Versions

- **A**: a full context made and entered in a table at the start of each call, taken out at its end
- **B** `haproxy-064`: the context made for each call, its large part only when somebody asks
- **C** `memcached-039`: contexts taken from a stock of finished ones, set again and put back
- **D** `wasmtime-016`: a small note in the frame of the call; the context is built from the notes when somebody asks
- **E** `wasmtime-016` + `haproxy-067`: the notes stand in one array that is kept

## Go straight to

- hits: nobody asks: **D** (`wasmtime-016`). Gain over A 13-18x, B 6.9-9.1x, C 2.3-3.9x, E 1.15-1.25x.
- hits: about 1 call in 100 asks; shape: flat calls: **D** (`wasmtime-016`). Gain over A 11x, B 5.6x, C 1.68-2.4x, E 1.14-1.15x.
- hits: about 1 call in 100 asks; shape: deeply nested calls: **C** (`memcached-039`). Gain over A 4.7-5.6x, B 2.5-3.1x, D 2.5-3.0x, E 2.4-2.8x.
- hits: 1 call in 5 or more asks: **C** (`memcached-039`). Gain over A 4.4-5.7x, B 2.6-5.7x, D 1.58-5.8x, E 1.62-6.0x.
- Anything else: **C** (`memcached-039`), the best over all measured cases without special needs. Gain over A 4.4-6.3x.

## Notes

- The notes must hold everything that the later construction needs. What changes during the call (time, state) must be written down at its start.
- A context that lives longer than its call must not point to notes: build it before the call ends. With C it must not go back to the stock while somebody still has it.
