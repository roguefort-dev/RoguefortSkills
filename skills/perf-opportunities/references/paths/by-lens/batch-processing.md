# Problems: batch-processing (13)

Format: `page | problem`. The page is ../<page>.md.

- constant-operand-in-a-batch | Add or multiply two columns of a batch, either of which may be a constant (one value for all rows).
- loop-with-one-recursive-statement | Process a block of samples with a statement that needs its last result and with work that does not.
- numbers-with-a-mark-added-up | Add up and count a column of numbers in which one special value means "missing": the smallest whole number, or NaN in a column of 64-bit floats.
- quoted-length-of-a-text-column | The total length of all texts of a column, lying in one block of bytes, when each text is quoted and each quote in it doubled.
- replace-one-character | Replace one byte value by another in a column of texts that lies in one block of bytes.
- several-totals-per-group | Compute several totals (sums, smallest, largest) for each group of a table.
- small-batches-after-a-filter | A filter cuts batches of 1,024 rows down to the rows that pass and hands them to the next step.
- sparse-matrix-times-vector | Multiply a sparse matrix, stored by rows as lists of column and value, by a vector of 64-bit floats.
- sum-of-number-objects | Add up a list of number objects, whole numbers of any size and floats.
- sums-per-group-with-rare-gaps | Add a column to the sum of the group of each row and note which groups got a value; some values are missing, as a bitmap shows.
- text-order-of-a-language | Compare or sort texts by the rules of a language: letters first, then accents, then upper and lower case.
- units-called-for-small-blocks | Call many small units of a sound engine one after the other for blocks of samples; each multiplies its input by a gain that is either one number or a signal.
- wide-letter-found-by-one-byte | Find a letter in a text with 16 bits for each letter.

Pages in other lists that use a technique of this lens: chain-of-array-operations, copy-text-with-rare-escapes, encode-a-block-of-numbers, file-name-from-an-address, formula-over-boxed-numbers, group-numbers-with-a-text-in-the-key, interpreted-fold-of-a-list, is-the-text-plain-ascii, names-that-are-mostly-normal, next-of-a-few-special-bytes, owner-of-each-item-in-a-batch, presence-runs-of-a-column, quote-a-name, rows-picked-from-many-batches, sort-values-of-any-type, spread-values-over-present-rows, time-cut-to-a-unit, utf-8-bytes-to-the-narrowest-text, utf-8-test-of-a-text-column
