# Problems: simd (42)

Format: `page | problem`. The page is ../<page>.md.

- add-the-lanes-of-one-vector | Add the eight 32-bit floats of one vector to one number.
- all-items-of-a-group-equal | Are all 32-bit numbers of a block equal?
- all-pairs-of-two-short-vectors | Step by step, multiply each of 4 (or 8) numbers by each of 4 (or 8) others, and add the products to a square of sums.
- any-item-passes-a-test | Does any item of a list pass a test (here: is any number zero)?
- ascii-lowercase | Change ASCII letters to lower case, other bytes unchanged.
- average-of-two-pictures | Average two pictures byte by byte, rounded up or down.
- average-of-two-whole-numbers | Average two arrays of 32-bit whole numbers without overflow, rounded down.
- batch-that-falls-apart | Find the nearest hit of each ray in a tree of boxes, with groups of eight rays that may take different ways.
- block-in-a-search-window | Find the first position with the smallest sum of absolute differences for a block of 16 x 16 samples in a search window.
- buffer-that-holds-one-known-value | Does every byte of a buffer have one given value?
- bytes-of-numbers-in-streams | Put the first bytes of all numbers into one stream, the second bytes into the next one and so on, as a step before packing.
- bytes-times-a-full-matrix | Multiply a vector of unsigned bytes (0 to 127) with a full matrix of signed bytes; the results have 32 bits.
- changed-places-of-a-small-board | List the places where two byte arrays of the same length differ.
- characters-of-a-set-in-16-bit-text | Find the next character that belongs to a small fixed set (ASCII) in text of 16-bit units.
- cipher-stream-over-a-message | Encrypt or decrypt a message with a cipher that makes numbered blocks of 64 bytes and mixes them into it (ChaCha20).
- clear-a-block-of-known-size | Set a block to zero whose size is known when the code is compiled, but not its address.
- complex-array-multiply | Multiply two arrays of complex numbers (real, imaginary, real, imaginary ...) and store the products.
- complex-multiply-with-parts-in-two-arrays | Multiply two arrays of complex numbers whose real and imaginary parts stand in arrays of their own.
- cosine-of-every-angle | The cosine of every angle of a list of 64-bit floats.
- counts-while-levels-are-written | Count how often each of a few small values (0 to 1, or 0 to 7) occurs in a list of 16-bit numbers.
- digests-of-many-messages | Compute the SHA-256 digests of a group of messages.
- distances-to-listed-rows | Compute the squared distances of one vector to the rows of a table whose numbers are in a list.
- dot-of-four-floats | Compute the dot product of vectors of four floats.
- ends-of-a-search-in-blocks | Search a byte in a text with vectors, and deal with the parts at both ends that do not fill a vector.
- equal-numbers-of-a-group-with-a-mask | Are those of 8 numbers that a mask marks all equal?
- escape-time-picture | For every point of a picture count the rounds of a small loop until the point leaves a circle.
- filter-with-an-outside-marker | Filter an 8-bit picture; each sample looks at neighbours two steps away, and those outside the picture must not count.
- filter-with-few-taps | Filter the rows of small blocks with eight weights, of which the outer ones are often zero.
- find-record-key-in-short-list | Find a key of ten 4-byte fields in a list of earlier keys.
- half-sample-errors-around-a-block | Compare a block of a picture with the four places half a sample to the left, right, above and below in another picture; each half sample is the rounded mean of two neighbours.
- items-interpolated-from-a-small-grid | Compute each item from four entries of a small grid of bytes, with four weights of its own.
- largest-of-a-list-with-missing-values | The largest number of a list of floats, where NaN stands for a missing value.
- largest-size-against-a-limit | Tell whether any number of a list, taken modulo m, is as far from zero as a limit or farther.
- nearest-of-a-few-centres | Find the nearest of a few centres for each item.
- position-of-largest-value | Find the largest number of a list and the place of its first occurrence.
- rotate-lanes-by-a-count | Rotate the numbers or bytes of one vector by a count that is known only at run time.
- samples-in-a-volume | Eight rays walk through a grid of densities; at each step every ray mixes the eight corners of its cell.
- sines-with-rare-large-angles | Work out the sine of a list of 32-bit floats, nearly all of them small angles but now and then a very large one.
- small-groups-of-costly-terms | Many small groups, each the sum of a few sines of 32-bit floats.
- streams-of-bytes-to-numbers | Join streams of bytes to numbers again: byte k of each number comes from stream k.
- sum-of-floats | Add up a list of floats.
- two-small-sums-from-tables | For each of many steps, two small table values are added up over a list of numbers.

Pages in other lists that use a technique of this lens: 16-bit-text-to-utf-8-in-a-new-buffer, absent-keys-and-table-fill, add-many-ids-to-a-set, add-packed-pixels, additions-that-must-stay-in-53-bits, aggregate-with-missing-values, all-codes-below-a-limit, all-values-between-two-limits, angle-from-a-cosine, angle-of-two-floats, any-number-that-is-not-zero, approximate-reciprocal, approximate-square-root, arc-sine-of-array, base64-text-in-lines, batches-of-mixed-kinds, best-function-for-this-processor, best-hits-by-score-and-number, best-n-of-many-values, bit-for-each-comparison, bit-planes-of-64-bytes, bit-planes-of-eight-bytes, bits-under-a-fixed-mask, blend-two-integers-by-a-weight, blocks-that-may-hold-a-wanted-key, blocks-with-an-equal-part, blur-both-ways, bounded-cache-asked-then-filled, bounds-of-a-range-asked-again, boxes-in-a-view-volume, boxes-in-the-world-in-a-view-volume, byte-flags-packed-to-bits, candidates-after-improvement, cascade-of-second-order-stages, centres-far-from-each-other, change-only-the-lanes-that-a-mask-selects, channels-to-packed-bytes, cheap-bound-before-exact-distance, checksum-of-fields-that-are-read, checksum-of-more-bytes, chunks-that-end-inside-a-character, code-under-any-of-several-prefixes, codes-checked-in-batches, colour-of-a-temperature, columns-with-gaps-to-rows, common-part-of-two-sequences, contexts-while-values-change, count-characters, count-per-hashed-key, count-rows-that-match, count-up-to-a-limit, counters-that-decay, covariance-of-a-few-channels, coverage-of-a-filled-outline, crc16-of-a-key, crc64-of-a-large-value, csv-block-to-columns, cube-root-of-array, decoded-blocks-in-a-small-cache, depth-cleared-beside-unused-bits, dft-of-composite-size, difference-that-needs-one-more-bit, differences-to-a-clamped-gradient, direction-of-gradient-vectors, distances-to-one-vector, distinct-values-of-many-lists, divisions-that-may-fail, edit-distance-of-short-texts, effect-with-equal-settings-for-each-voice, end-of-nested-comments, entries-listed-in-order-of-names, error-sum-with-a-limit, errors-against-one-block, exponential-line-between-two-levels, exponential-of-array, far-letters-behind-percent-signs, few-bytes-around-a-hit, fields-of-the-same-records-in-and-out, filter-column-by-bitmap, filter-columns-with-borders, filter-settings-asked-at-each-block, filter-whose-setting-glides, first-byte-of-a-class, first-characters-of-each-text, first-letter-outside-ascii, flags-of-changed-parts, float-to-table-index, formula-with-products-of-three-numbers, four-sums-over-few-steps, gradient-noise-at-one-place, group-of-queries-against-boxes, groups-by-two-small-keys, hardware-cipher-rounds-over-many-blocks, hash-a-record-of-short-texts, hash-table-nearly-full, hexadecimal-text-to-bytes, intersect-two-sorted-lists, keys-of-a-table-that-is-filled-once, larger-of-two-with-missing-values, levels-packed-and-counted, log-line-from-its-parts, lower-case-header-name, lower-triangle-times-matrix, mostly-zero-bytes-times-a-small-matrix, names-written-in-title-case, newest-symbol-to-the-front, one-over-the-root-of-many-numbers, one-record-for-each-set-bit, ones-in-a-bitmap, outputs-that-are-signed-sums, page-with-levels-and-codes, partly-filled-blocks, place-of-the-nth-character, polynomial-fitted-to-each-window, positions-of-matching-slots, prefix-sums-in-single-precision, products-with-a-common-factor, queries-through-many-stages, rows-of-a-csv-block, set-of-texts-behind-pointers, short-text-keys-in-a-table, sine-and-cosine-of-every-angle, slot-for-a-word-in-a-match-table, smallest-of-a-column-with-missing-values, stored-signal-read-between-its-samples, sum-of-4-to-200-terms, sum-of-magnitudes-with-a-limit, sum-that-may-overflow, take-excluded-ids-out, tangent-of-angles, tests-on-half-floats, text-column-in-one-piece, three-valued-and-of-flag-bytes, time-of-a-log-line, totals-by-a-short-key, transform-modulo-a-small-prime, two-columns-with-missing-values, unpack-short-blocks-of-values, use-counts-in-little-memory, value-for-each-constant, vector-with-gaps-read-many-times, visit-hit-children, voice-with-controls-that-settle, width-of-search-nodes, words-within-a-small-distance
