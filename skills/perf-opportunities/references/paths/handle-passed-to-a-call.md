# Handle passed to a call

Problem: Pass a shared object with a count of its users to a function that only uses it during the call.

Search words: reference count, shared_ptr, borrow, refcount

## Versions

- **A**: the count goes up before the call and down after it, with atomic additions
- **B**: the count goes up and down with plain additions. Not if handles of the object are used by more than one thread.
- **C** `tokio-064`: the function gets a reference, and the count stays as it is. Not if the function may keep the handle after it returns.
- **D** `tokio-064`: the function gets a reference and counts up itself only if it keeps the handle

## Go straight to

- size: any: **C** (`tokio-064`). Gain over A 2.5x, B 1.13x, D 2.0x.
  - If the function may keep the handle after it returns: **B**. Gain over A 2.2x, D 1.77-1.78x.
    - If handles of the object are used by more than one thread: **D** (`tokio-064`). Gain over A 1.24-1.26x.

## Notes

- See the path `count-kept-by-one-thread` if the count is a plain statistic.
- See the path `object-shared-by-all-calls` if several threads call at the same time, and the object outlives all of them.
- See the path `references-held-in-variables` if an interpreter holds the references in its own variables, so that the lender of a reference is not known.
- In the measurement of D one call in 64 kept the handle.
