# Logger or counter looked up by name

Problem: Use a logger or a counter again and again that a registry knows by its name.

Search words: handle, metrics

## Versions

- **A**: each use looks the name up in a table, under a lock
- **B** `kafka-172` + `jemalloc-161`: the name is looked up once; the pointer is kept, for a logger once for each class, and each use goes through it

## Go straight to

- use: each of many short-lived objects asks for its logger, or one counter is read from outside again and again: **B** (`kafka-172` + `jemalloc-161`). Gain over A 18-24x.

## Notes

- See the path `metric-kept-under-a-name` if the program raises the counter itself.
- The pointer must keep the logger or the counter alive. With a plain address it must never be removed while somebody uses it.
- Measured on one thread, with a cheap hash and 300 or 500 names. With several threads the lock comes on top.
