# Problems: platform (21)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- and-not-in-generated-code | Generated code needs the bits of one register that are not set in another one. | andn, pdep, bmi, bit clear
- error-landing-set-up-for-each-block | Small blocks of work can meet a rare fatal error that ends them from deep inside. | exception, longjmp, trap, unwind
- four-small-colours-in-generated-code | Generated code spreads four colours of 4 bits each over the four bytes of a register. | pdep, nibble, expand, unpack
- hash-of-bytes-on-a-64-bit-machine | Compute a fast hash of a block of bytes on a processor with 64-bit registers. | xxhash, multiply, hash function
- larger-of-two-with-missing-values | The larger of two floats, pair by pair, where NaN stands for a missing value and the other number is wanted. | fmax
- memory-pool-registered-with-a-device | Make a pool of buffers of 2 KB, which lies in large pages of 2 MB, known to a device that keeps a few address translations and reads the others from memory. All figures are counted, none is a time. | rdma, memory region, iommu, dma, hugepages
- memory-shared-by-two-programs | Make a block of memory that two programs can map, use it and drop it. | shared memory, mmap, memfd, shm
- number-of-the-parent-process | Find the number of the process that started this one, on Windows. | toolhelp, getppid, ntquery, system call
- power-of-complex-numbers-in-decibels | Turn an array of complex numbers into their power in decibels. | log10, spectrogram, magnitude, log2
- product-of-two-64-bit-numbers | Multiply two 64-bit numbers and keep all 128 bits of the product. | mulx, widening, mul_hi
- recursive-filter-in-fixed-point | Run a recursive filter with 32-bit fixed-point numbers, in which each output needs the one before. | iir, biquad, multiply-high, fixed point
- signal-to-one-waiting-thread | On Windows, one thread gives a signal to a waiting thread, which gives one back. | event, semaphore, waitonaddress, srwlock, handoff
- sleep-of-one-millisecond | A program on Windows sleeps for 1 ms again and again. | timer resolution, timebeginperiod, waitable timer
- small-write-that-must-reach-the-file | Write 4 KB to a file on Windows and flush them, again and again. | fsync, flushfilebuffers, preallocate, write through, sqlite
- structure-of-json-without-vectors | Find the brackets, commas, colons and starts of values in a JSON text on a machine without vector instructions. | swar, tokenizer, set bits, parser
- table-read-by-generated-code | Generated code reads a table at a fixed address many times in each block. | rip-relative, constant pool, addressing mode, base register
- utf-8-to-utf-16-on-windows | Turn valid UTF-8 text into UTF-16. | transcode, unicode, surrogate, ascii
- variable-of-each-thread | Read and change a variable of which each thread has its own copy. | tls, base pointer, cached, local copy
- vector-width-beside-other-work | A kernel that can use vectors of 512 bits runs between other work with single numbers; choose the width. | avx-512, frequency, license, downclocking, simd width
- wide-result-of-a-helper | A helper returns a value of 16 bytes to generated code. | calling convention, xmm, abi
- written-lines-pushed-out-of-the-cache | Bring a range of memory that was just written out of the caches, so that a device that does not look into them sees it. | cache flush, clwb, clflush, dma, coherence

Pages in other lists that use a technique of this lens: 40. The lines of ../../index/platform.md name them.
