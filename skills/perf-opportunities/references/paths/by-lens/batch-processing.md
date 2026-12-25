# Problems: batch-processing (14)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- batch-copied-into-buffers-of-fixed-size | Copy each packet of a batch into empty buffers of a fixed size, and cut those that do not fit. | fragment, scatter, mtu, rx burst
- constant-operand-in-a-batch | Add or multiply two columns of a batch, either of which may be a constant (one value for all rows). | broadcast, scalar, constant vector, vectorized execution
- loop-with-one-recursive-statement | Process a block of samples with a statement that needs its last result and with work that does not. | loop fission, recurrence
- numbers-with-a-mark-added-up | Add up and count a column of numbers in which one special value means "missing": the smallest whole number, or NaN in a column of 64-bit floats. | sentinel, masked sum, nullable
- quoted-length-of-a-text-column | The total length of all texts of a column, lying in one block of bytes, when each text is quoted and each quote in it doubled. | csv, escape, popcount
- replace-one-character | Replace one byte value by another in a column of texts that lies in one block of bytes. | swar, memchr, memcpy
- several-totals-per-group | Compute several totals (sums, smallest, largest) for each group of a table. | aggregation, group by, accumulator, columnar
- small-batches-after-a-filter | A filter cuts batches of 1,024 rows down to the rows that pass and hands them to the next step. | coalesce, compact, selection vector, concat
- sparse-matrix-times-vector | Multiply a sparse matrix, stored by rows as lists of column and value, by a vector of 64-bit floats. | spmv, csr
- sum-of-number-objects | Add up a list of number objects, whole numbers of any size and floats. | bignum, type check, boxing, exact sum
- sums-per-group-with-rare-gaps | Add a column to the sum of the group of each row and note which groups got a value; some values are missing, as a bitmap shows. | null bitmap, validity bitmap, aggregate, set bits
- text-order-of-a-language | Compare or sort texts by the rules of a language: letters first, then accents, then upper and lower case. | collation, sort key, unicode, ascii, icu
- units-called-for-small-blocks | Call many small units of a sound engine one after the other for blocks of samples; each multiplies its input by a gain that is either one number or a signal. | dsp graph, specialization, audio, virtual call
- wide-letter-found-by-one-byte | Find a letter in a text with 16 bits for each letter. | memchr, utf-16, swar, movemask

Pages in other lists that use a technique of this lens: 19. The lines of ../../index/batch-processing.md name them.
