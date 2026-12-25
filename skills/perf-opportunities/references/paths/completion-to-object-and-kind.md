# Completion to object and kind

Problem: A completion brings back one 64-bit number: find the object and the kind of operation that belong to it.

Search words: io_uring, tagged pointer, user data, handle, epoll

## Versions

- **A**: a hash table from the number to object and kind
- **B**: a small record allocated for each operation; its address is the number. Not if an object can be freed while one of its operations is under way.
- **C** `curl-015`: an array of slots; the number is the index of a slot, with a count of its uses in the upper half
- **D** `seastar-093` + `tokio-100`: a record for each kind stands inside the object; its address is the number. Not if an object can be freed while one of its operations is under way.
- **E** `nginx-039` + `tokio-100`: the address of the object is the number, with the kind in its low bits. Not if an object can be freed while one of its operations is under way.

## Go straight to

- size: any: **E** (`nginx-039` + `tokio-100`). Gain over A 2.5-4.8x, B 4.1-13x, C 1.38-2.7x, D 1.09-2.0x.
  - If an object can be freed while one of its operations is under way: **C** (`curl-015`). Gain over A 1.71-2.1x.

## Notes

- E: the objects must be aligned to at least as many bytes as there are kinds.
- C: the count of uses shows a completion that comes too late or twice; D and E would touch freed memory.
- C: the array needs a slot for each operation that can be under way at once, or it must grow when no slot is free.
