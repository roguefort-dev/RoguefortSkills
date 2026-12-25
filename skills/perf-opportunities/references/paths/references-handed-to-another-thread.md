# References handed to another thread

Problem: One thread takes a reference to a buffer for each piece of work and hands the work on; a second thread gives the references back.

Search words: reference count, command buffer, refcount

## Versions

- **A**: one atomic addition and one atomic subtraction for each piece of work
- **B** `mesa-117`: the first thread takes 1,000 references at once and hands them out from a counter of its own. Not if code tests the count for "only one user".
- **C** `v8-174`: the second thread collects what it gives back in a table of 64 places and subtracts the sums at the end of a batch or when a place is needed. Not if code tests the count for "only one user".
- **D** `mesa-117` + `v8-174`: both. Not if code tests the count for "only one user".
- **E** `netty-122`: two counts: the first thread counts up without an atomic operation, the second counts down atomically in another word. Not if code tests the count for "only one user".
- **F** `netty-122`: the same, and neighbours with the same buffer are counted together and stored without an atomic addition. Not if code tests the count for "only one user". Not if several threads can give references back.
- **G** `rocksdb-167`: one reference for each buffer and batch, however often the batch uses it; the buffer notes the last batch that took one
- **H** `duckstation-172`: no references: the buffer notes the number of the last batch that uses it, and the second thread tells which batch it has finished. Not if batches can end in another order, or if somebody else holds references to the same buffers.

## Go straight to

- size: 16 buffers or fewer: **H** (`duckstation-172`). Gain over A 9.6-35x, B 5.0-5.7x, C 6.7-8.1x, D 2.7-3.5x, E 4.9-5.5x, F 1.99-3.0x, G 1.25-2.2x.
  - If batches can end in another order, or if somebody else holds references to the same buffers: **G** (`rocksdb-167`). Gain over A 4.4-28x, B 2.5-4.6x, C 3.1-5.4x, D 1.53-2.2x, E 2.4-4.4x, F 1.18-1.72x.
- size: thousands of buffers; order: another buffer each time: **H** (`duckstation-172`). Gain over A 6.3-6.8x, B 5.4-5.8x, C 6.2-6.7x, D 5.7-6.3x, E 5.0-5.4x, F 2.1-2.3x, G 9.4-10x.
  - If batches can end in another order, or if somebody else holds references to the same buffers: **F** (`netty-122`). Gain over A 2.9x, B 2.5x, C 2.9x, D 2.7x, E 2.3x, G 4.3-4.4x.
    - If code tests the count for "only one user": **A**. Gain over G 1.47-1.50x.
- size: thousands of buffers; order: about 20 times the same one in a row: **H** (`duckstation-172`). Gain over A 5.7-6.1x, B 4.7-4.9x, C 5.7-6.0x, D 3.2-3.3x, E 4.8-5.0x, F 2.5-2.7x, G 2.2-2.3x.
  - If batches can end in another order, or if somebody else holds references to the same buffers: **G** (`rocksdb-167`). Gain over A 2.6-2.7x, B 2.2x, C 2.6x, D 1.46-1.48x, E 2.2x, F 1.17-1.18x.
- Anything else: **G** (`rocksdb-167`), the best over all measured cases without special needs. Gain over A 0.67-28x. Slower than A in "4096 buffers, runs of about 1: ns per draw" (compiled with AVX-512).

## Notes

- Measured with batches of 512 pieces and two threads on two cores of one die. In G the first thread alone may take references.
- With B the first thread must give back what is left of its 1,000 when it stops using the buffer. The buffer is free only after both threads have settled their counters.
- In E and F the buffer is free when both counts are equal and the first thread takes no more. The counts may wrap around.
- In H a buffer is free when the finished batch is not smaller than its number; batches must not have so many that the numbers wrap.
