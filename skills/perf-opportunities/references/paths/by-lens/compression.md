# Problems: compression (44)

Format: `page | problem`. The page is ../<page>.md.

- aggregate-with-missing-values | Add up a column of numbers in which a bitmap marks the missing ones.
- all-subsets-of-a-mask-in-a-list | Write down all subsets of the set bits of a 64-bit mask, in rising order.
- all-subsets-of-a-mask-visited | Go through all subsets of the set bits of a 64-bit mask in rising order and use each one once.
- arguments-that-are-mostly-small | Store a stream of operations, some with an argument that is nearly always below 256 and never above 65,535, and run through it.
- array-of-small-numbers-from-a-file | Read an array of 16-bit numbers, most of them small, from a file.
- best-n-of-small-whole-numbers | Find the n smallest of many whole numbers that lie between 0 and 64, with their places; of equal ones the first.
- bit-planes-of-64-bytes | Turn blocks of 64 bytes into 8 planes of 64 bits.
- bit-planes-of-eight-bytes | Turn 8 bytes into 8 bit planes: byte p of the result holds bit p of all 8 bytes.
- bits-under-a-fixed-mask | Collect the bits of a 32-bit number that lie under a mask known to the program and move them together.
- blocks-with-an-equal-part | Look among the last blocks of 16 bytes for one that agrees with a given block in its upper n bits and in its mode bits.
- byte-flags-packed-to-bits | Pack flags of one byte each into bits, the first flag into the highest bit; every value but 0 counts as true.
- codes-of-up-to-12-bits | Read codes of 1 to 12 bits, whose widths are known, from a stream with the lowest bit first.
- codes-of-zeros-and-low-bits-read | Read numbers that are stored as a run of zeros, a one and k low bits (Rice codes), highest bit first.
- codes-of-zeros-and-low-bits-written | Write numbers as a run of zeros, a one and k low bits (Rice codes), highest bit first.
- column-built-value-by-value | Build a column of values and a bitmap that says which ones are missing.
- column-of-mostly-defaults | Work on a column in which most rows hold 0: sum and minimum of a function, a filter, or an addition to another column.
- columns-with-gaps-to-rows | Turn many columns with missing values into a list of (column, value) for each row.
- comparisons-of-half-floats | Count the pairs of 16-bit floats of which the first is less than the second.
- csv-block-to-columns | Read a block of text with rows of cells, some in quotes, into typed columns.
- decimal-floats-in-few-bits | Keep a column of 64-bit floats that were decimal numbers (prices, readings) in blocks, so that every value comes back bit for bit.
- decode-short-runs | Decode many short runs of wanted rows out of a packed column.
- directions-in-few-bytes | Store vectors of length 1 in 4 bytes each and get them back.
- element-of-an-object-by-number | Read elements of many objects; each access has the number of an object and an index in it.
- encode-a-block-of-numbers | Encode a block of 64-bit numbers of a time series small, and decode it again.
- equality-of-short-texts | Test whether two texts are equal that are kept as 16-byte views: a length, then up to 12 bytes, or 4 bytes and a place in a buffer.
- gap-marked-from-both-ends | Fill a gap with a number that can be read from either end: six bits in each byte, a mark on the first and on the last byte.
- hexadecimal-text-to-bytes | Turn text of hexadecimal digits into bytes, and say no if a character is no digit.
- letters-in-fewer-bits | Store texts of small letters, digits and a few signs, and read them back.
- mostly-zero-bytes-times-a-small-matrix | Multiply a vector of whole numbers from 0 to 127, most of them zero, with a small matrix of signed bytes.
- number-inside-sorted-keys | Write a number, in groups of 7 bits, into keys that are stored sorted and share their beginnings.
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
- two-blocks-combined-at-a-bit | Join two blocks of 16 bytes: the upper n bits come from one, the rest from the other.
- two-columns-that-step-alike | Two rising columns of a table are stored in few bytes and are read in order or searched.
- unpack-short-blocks-of-values | Unpack a short run of values of 1 to 8 bits that lies in a block of 16 bytes.

Pages in other lists that use a technique of this lens: addresses-in-order, best-hits-by-score-and-number, bits-of-listed-rows, bits-under-a-mask-from-outside, byte-that-takes-a-marker-behind-it, checksum-of-fields-that-are-read, codes-for-a-picture-in-parts, counts-over-parts-with-own-dictionaries, counts-while-levels-are-written, date-of-a-request-header, dates-in-a-given-pattern, dictionary-rows-in-small-batches, evenly-spread-points-scrambled, far-letters-behind-percent-signs, filter-column-by-bitmap, filter-columns-by-rows-or-mask, filter-several-columns-by-one-mask, flags-stored-as-runs-to-a-bitmap, nearest-pattern-of-a-grouping, numbers-of-a-record-all-finite, one-record-for-each-set-bit, positions-of-matching-slots, records-in-repetition-levels, short-text-in-each-object, spread-values-over-present-rows, two-columns-with-missing-values, unescape-into-a-new-text, words-within-a-small-distance
