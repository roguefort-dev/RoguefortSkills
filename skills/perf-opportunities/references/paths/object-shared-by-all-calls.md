# Object shared by all calls

Problem: Let every call use an object that lives longer than all calls and that all threads share.

Search words: reference count, shared_ptr, borrow, refcount, singleton

## Versions

- **A**: every call copies the counted pointer and drops it at its end
- **B** `rocksdb-167`: the call only borrows the object; nothing is counted. Not if a call may keep the object for later work.
- **C** `rocksdb-167`: each thread has a counted pointer of its own, with a counter that no other thread uses
- **D** `tokio-064`: the call borrows the object, and the pointer is counted only when the call keeps it

## Go straight to

- threads: one; size: short calls: **B** (`rocksdb-167`). Gain over A 1.29-1.37x, C 1.25-1.28x.
  - If a call may keep the object for later work: **A**. Gain over C 0.94-0.96x.
- threads: one; size: calls of about 60 ns: **A**. Gain over B 1.00x, C 1.00-1.01x.
- threads: two or more; use: no call keeps the object: **B** (`rocksdb-167`). Gain over A 2.3-72x, C 0.99-3.3x.
  - If a call may keep the object for later work: **C** (`rocksdb-167`). Gain over A 2.3-23x.
- threads: two or more; use: a few calls keep the object: **D** (`tokio-064`). Gain over A 2.6-11x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `owners-counted-by-their-own-thread` if the objects must be counted because their end is not known.
- See the path `handle-passed-to-a-call` if the handles of an object stay with one thread, or its end is open.
- See the path `references-held-in-variables` if an interpreter moves references between variables all the time.
- B and D need someone who holds the object until the last call has ended.
- In C the object lives until every thread has given up its own pointer.
