# Problems: compression (22)

Format: `page | problem`. The page is ../<page>.md.

- aggregate-with-missing-values | Add up a column of numbers in which a bitmap marks the missing ones.
- arguments-that-are-mostly-small | Store a stream of operations, some with an argument that is nearly always below 256 and never above 65,535, and run through it.
- array-of-small-numbers-from-a-file | Read an array of 16-bit numbers, most of them small, from a file.
- best-n-of-small-whole-numbers | Find the n smallest of many whole numbers that lie between 0 and 64, with their places; of equal ones the first.
- column-of-mostly-defaults | Work on a column in which most rows hold 0: sum and minimum of a function, a filter, or an addition to another column.
- comparisons-of-half-floats | Count the pairs of 16-bit floats of which the first is less than the second.
- equality-of-short-texts | Test whether two texts are equal that are kept as 16-byte views: a length, then up to 12 bytes, or 4 bytes and a place in a buffer.
- letters-in-fewer-bits | Store texts of small letters, digits and a few signs, and read them back.
- mostly-zero-bytes-times-a-small-matrix | Multiply a vector of whole numbers from 0 to 127, most of them zero, with a small matrix of signed bytes.
- offsets-of-texts-before-a-compressor | Write the offsets of a text column (32 bits each) so that they take little room, and read them back as offsets.
- one-model-size-chosen-by-its-error | Of the predictors with 1, 2, 3 ... up to n coefficients, only the one with the best error is wanted.
- ones-in-a-bitmap | Count the set bits of a byte array.
- order-of-short-texts | Order texts that are kept as 16-byte views: a length, then up to 12 bytes, or 4 bytes and a place in a buffer.
- pack-groups-with-shared-codes | Write groups of short bit fields.
- packet-numbers-seen-before | Refuse packets whose number was seen before or is older than a window.
- page-with-levels-and-codes | Decode a page of a column: a flag for each row says whether there is a value, and codes for the values are looked up in a dictionary; flags and codes are stored as runs and packed groups.
- present-values-appended-to-an-output | Append the present values of a column with gaps to an output, one behind the other.
- small-numbers-in-seven-bit-groups | Write whole numbers of up to 21 bits in groups of seven bits, with a flag in each byte that says whether another one follows.
- smallest-of-a-column-with-missing-values | Find the smallest value of a column in which a bitmap marks the missing ones.
- tests-on-half-floats | Count how many floats of 16 bits are not zero (both zeros count as zero, NaN does not).
- two-columns-that-step-alike | Two rising columns of a table are stored in few bytes and are read in order or searched.
- unpack-short-blocks-of-values | Unpack a short run of values of 1 to 8 bits that lies in a block of 16 bytes.

Pages in other lists that use a technique of this lens: addresses-in-order, best-hits-by-score-and-number, checksum-of-fields-that-are-read, codes-for-a-picture-in-parts, dictionary-rows-in-small-batches, flags-stored-as-runs-to-a-bitmap, nearest-pattern-of-a-grouping, numbers-of-a-record-all-finite, one-record-for-each-set-bit, positions-of-matching-slots, records-in-repetition-levels, short-text-in-each-object, spread-values-over-present-rows, two-columns-with-missing-values, unescape-into-a-new-text, words-within-a-small-distance
