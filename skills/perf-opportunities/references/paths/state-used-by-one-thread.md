# State used by one thread

Problem: Update a small table that only one thread uses.

Search words: thread-local, lock-free, non-atomic

## Versions

- **A**: a lock around each update
- **B**: a lock for many readers or one writer around each update
- **C** `envoy-113`: a flag is set and cleared around each update and stops the program if it is already set. Not if a second thread can come at the same time.
- **D** `envoy-113`: the update without any guard. Not if a second thread can come at the same time.
- **E** `jemalloc-115`: the critical section of the system around each update
- **F** `jemalloc-115`: the slim lock of the system around each update
- **G**: a lock object of the kernel around each update

## Go straight to

- size: any: **D** (`envoy-113`). Gain over A 4.0-4.6x, B 4.2-4.7x, C 1.32-1.44x, E 6.2-7.1x, F 4.6-5.2x, G 560-641x.
  - If a second thread can come at the same time: **A**. Gain over B 1.02-1.04x, E 1.53-1.56x, F 1.13-1.15x, G 139-141x.

## Notes

- See the path `count-kept-by-one-thread` if the state is only a counter.
- The locks were always free here. Nothing was measured with threads that wait for each other.
- C is a good guard while a program is being changed: it finds the second thread instead of hiding it.
- E to G were measured with the locks of Windows, A and B with those of the Rust library.
