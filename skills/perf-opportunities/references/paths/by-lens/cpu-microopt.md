# Problems: cpu-microopt (49)

Format: `page | problem`. The page is ../<page>.md.

- add-packed-pixels | Add two images of 5-6-5 bit pixels, where each channel stops at its largest value.
- angle-below-a-limit | Given the cosine of an angle, test whether the angle is below a limit.
- angle-from-a-cosine | The arc cosine of every float of a list.
- angle-of-two-floats | The angle of many vectors of two floats (atan2).
- bit-for-each-comparison | Compare two columns, write one bit for each row and count the rows that fail.
- both-ends-of-a-range | Find both ends of a range in a sorted array.
- calculation-on-both-sides-of-a-branch | Both sides of a branch compute the same value and then use it differently.
- checksum-of-fields-that-are-read | A parser takes fields of different widths out of a frame, and the 16-bit CRC of the frame is needed at its end.
- correlation-at-many-lags | The sums of products of a signal with another one, or with itself, at many neighbouring lags.
- cosine-above-a-limit | Test for pairs of vectors whether the product of the normalised first one with the second is above a limit greater than zero.
- cost-in-bits-of-several-symbols | The cost in bits of a group of symbols: a sum of logarithms.
- crc16-of-a-key | The CRC-16 with the polynomial x^16 + x^12 + x^5 + 1 of a block of bytes.
- cube-root-of-doubles | The cube root of every positive 64-bit float of a list, to nearly all digits.
- digest-over-scattered-pieces | A digest or checksum over a message that lies in several pieces.
- each-member-of-a-set-as-a-mask | Go through the members of a 64-bit set and use each one as a mask with a single bit.
- flags-stored-as-runs-to-a-bitmap | Turn flags that are stored as runs and packed groups into a bitmap.
- fractions-to-half-floats | Turn 16-bit whole numbers p, which mean p / 65536, into 16-bit floats, cut off and not rounded.
- hash-of-a-large-buffer | Compute a 64-bit hash of a buffer.
- largest-size-without-its-place | Find the largest absolute value of a list of 16-bit numbers.
- length-of-long-vector | The length (2-norm) of a vector without squares that leave the number range.
- log-line-from-its-parts | Write a line of a log from time, level, path, status, size and duration.
- lower-case-header-name | Check a short name for illegal bytes and make it lower case.
- multiply-by-a-huge-power-of-two | Multiply 64-bit floats by 2^e, where 2^e alone may be out of range although the result is not.
- names-written-in-title-case | Bring short ASCII names to the form Content-Type in place: upper case at the start and after a dash, else lower case.
- none-one-or-several-members | Tell whether a 64-bit set has no member, one, or several.
- operations-on-values-of-mixed-types | An operator of an interpreter that takes values of any type.
- pairs-copied-right-after-writing | Two halves are stored one after the other, and shortly afterwards the pair is copied.
- place-of-the-nth-character | Find the byte position of the n-th character of a UTF-8 text.
- power-with-an-exact-product | Raise one number to many powers in 32-bit floats, as 2 to the power of (y times log2 x).
- product-brought-below-a-long-modulus | Bring a number of up to 510 bits (a product) below 2^255 - 19.
- product-of-many-factors | The product of many positive numbers that leaves the number range on the way.
- quotient-compared-with-listed-values | Test whether x / z modulo a large prime is one of a few listed values.
- search-that-finds-few-matches | A compressor with a hash table of positions looks for an earlier equal word; how does it move on after a try without success?
- short-tail-read-back-at-once | Write three of four 32-bit lanes to memory, and soon afterwards load the same place.
- side-of-a-plane | Test for many points or vectors whether their product with a direction is above zero.
- slot-for-a-word-in-a-match-table | Work out where a compressor looks up the next bytes in its table of earlier positions.
- smooth-filter-inside-an-average | Average many samples of a picture for each pixel, each read through a smooth filter of 4 x 4 texels.
- smoother-of-a-control-value | Smooth a control value sample by sample toward a target that changes once for a block.
- smoother-with-a-constant-gain | Smooth a control value sample by sample toward a target that changes once for a block, and multiply it with a constant gain.
- spread-values-over-present-rows | Spread packed values over the rows of a column, by a bitmap of the rows that have one; the others get a mark.
- sum-of-whole-numbers-in-floats | Add up floats that hold whole numbers; the largest possible sum of sizes stays below 2 to the power 24.
- sum-that-may-overflow | Add up signed whole numbers and report an overflow.
- table-of-ids-or-hashes | Look up and insert whole-number keys (ids, or hashes) in a hash table that takes the place from the low bits and a short tag from the top bits.
- three-valued-and-of-conditions | Several conditions, each true, false or missing for a row, are joined by "and"; their values lie in bitmaps.
- three-valued-and-of-flag-bytes | Several conditions, each true, false or missing for a row, are joined by "and"; their values lie in one byte for each row.
- transform-modulo-a-small-prime | A number transform of 256 values modulo a small prime (3,329) in passes of products, sums and differences.
- two-columns-with-missing-values | Two columns, each with a bitmap of the rows that have a value, are joined by an operation; a row without both values gets none.
- two-to-the-power-of-x | 2 to the power of x for every 64-bit float of a list.
- vector-with-gaps-read-many-times | The rows of a matrix are multiplied by a vector whose items lie far apart in memory.

Pages in other lists that use a technique of this lens: arguments-that-are-mostly-small, best-hits-by-score-and-number, boxes-in-the-world-in-a-view-volume, certificates-of-many-sessions, chain-of-loose-differences, change-only-the-lanes-that-a-mask-selects, changed-places-of-a-small-board, changes-since-the-last-look, characters-of-a-set-in-16-bit-text, claimed-inverses-to-check, common-divisor-of-long-numbers, common-ids-of-several-lists, cosine-of-every-angle, counts-lowered-through-a-structure, dead-objects-swept-into-free-lists, differences-in-loose-words, documents-cut-from-a-stream, entries-with-own-lifetimes, equality-of-short-texts, few-fields-by-name, fields-of-messages-found-by-name, first-characters-of-each-text, formulas-on-a-stack-machine, hyperbolic-sine-and-tangent, integer-with-its-length-in-front, inverses-modulo-a-prime, keys-that-agree-in-the-low-bits, lanes-that-a-mask-selects-in-memory, largest-level-that-fits, largest-size-against-a-limit, letters-drawn-from-an-alphabet, letters-that-a-narrow-code-lacks, lone-items-between-two-points, many-delay-lines-with-feedback, many-equations-of-signatures, many-keys-searched-in-one-sorted-list, nearest-pattern-of-a-grouping, nudge-values-of-a-small-grid, objects-found-by-a-counted-number, objects-that-form-circles, one-record-for-each-set-bit, ones-in-a-bitmap, order-of-short-texts, page-with-levels-and-codes, position-of-largest-value, positions-of-matching-slots, prefix-sums-in-single-precision, present-values-appended-to-an-output, random-entry-of-a-table, records-in-repetition-levels, rising-keys-in-a-sorted-list, room-for-powers-of-ten, rotate-by-a-secret-amount, short-text-keys-in-a-table, size-of-n-values-at-a-level, solve-small-symmetric-system, square-of-a-long-number, steps-through-a-volume-with-empty-space, sum-of-4-to-200-terms, sum-of-floats, sum-of-loose-differences, sum-of-number-objects, table-of-multiples-for-one-use, tangent-of-angles, tiles-missing-in-a-batch, time-of-a-log-line, two-small-sums-from-tables, unused-low-bits-of-a-block, use-counts-in-little-memory, voice-with-controls-that-settle, window-over-ring-buffer
