# Trace of an error in layers

Problem: Give the caller of many nested functions an error with the call stack of the place where it began.

Search words: backtrace, exception, unwind, stack trace, symbolize

## Versions

- **A**: every layer that passes the error on writes the whole call stack into it
- **B** `wasmtime-095`: a layer writes the call stack only if the error holds none yet
- **C** `wasmtime-096` + `wasmtime-095`: every function links a small record to the one of its caller; when the error is made, the chain of records is copied once. Not if your functions cannot all keep a record in a chain.
- **D** `netty-084`: a ready error without any trace is returned. Not if the trace is needed.

## Go straight to

- hits: one call in 100 fails, or more: **D** (`netty-084`). Gain over A 4.6-795x, B 1.29-158x, C 1.06-17x.
  - If the trace is needed: **C** (`wasmtime-096` + `wasmtime-095`). Gain over A 4.2-99x, B 1.16-9.1x.
    - If your functions cannot all keep a record in a chain: **B** (`wasmtime-095`). Gain over A 1.84-20x.

## Notes

- C makes its records in every call, also without an error. With 3 layers that cost up to an eighth of the time of B, with 30 layers nothing that could be measured.
- Measured on Windows with the function of the system that walks the stack. Another way to walk it can be faster or much slower.
- An error that is kept and used again would show an old trace: only the errors of D may be shared.
- Not exactly the same result: within the number of frames in the trace; the value of the error is the same.
