# Problems: lookup-tables (47)

Format: `page | problem`. The page is ../<page>.md.

- base64-text-decoded-over-itself | Decode a Base64 text into bytes and find wrong characters; the text itself is no longer needed.
- best-split-of-a-list-by-a-costly-score | Find the cuts of a sorted list into eight parts with the smallest total cost; the cost of a part holds powers of its size and of a length.
- bright-colours-in-32-bits | Keep three non-negative colour values with a wide range in four to six bytes.
- codes-in-counting-order-turned-around | Make the codes of a prefix code from a list of lengths, with each code turned around so that its last bit comes first.
- colour-of-a-temperature | Work out three smooth curves (the colour of a glowing body) for one temperature or a list of them.
- colours-of-five-bits-to-bytes | Turn pixels with 5 bits for each channel into pixels with a byte for each channel.
- correct-one-bit-error | Correct one wrong bit in a code word of 64 data bits and 8 check bits, and report words with two wrong bits.
- cost-of-many-equal-decisions | Add up what a number written as a run of ones and a zero costs under a chance that adapts after each bit.
- cost-table-for-all-bit-patterns | Fill a table with the cost of every number of n bits, where each bit has its own cost for 0 and for 1.
- costs-asked-by-bit-pattern | Get the summed cost of the bits of many numbers, for costs that change after a while, so that a table must be built again.
- dim-packed-pixels | Scale an image of 5-6-5 bit pixels by a brightness.
- direction-of-gradient-vectors | Turn pairs of signed whole numbers x and y into an angle in 256 steps of a turn.
- few-addresses-that-have-a-handler | Ask at every read whether its address has a handler (a patch, a watch, a device), when only a few addresses have one.
- functions-from-small-tables | Compute a rough e^-x for whole numbers with 16 bits behind the point.
- gains-between-two-speakers | Compute the cosine and the sine of one angle between 0 and a quarter turn, as gains for two speakers.
- handler-for-address | Find for each address of an emulated machine the memory or the device that belongs to it, and read there.
- integer-square-root | Compute the rounded-down square root of whole numbers of up to 32 bits.
- inverse-of-a-falloff | Turn random numbers into distances by inverting a falloff that is the sum of two exponentials, where r is wanted for a given u = 1 - exp(-r) / 4 - 3 * exp(-r / 3) / 4.
- largest-level-that-fits | Given n values and a limit in bits, find the largest level whose packed size stays within the limit, or report that none does.
- light-to-display-bytes | Turn linear light, as 32-bit numbers from 0 to 1, into bytes with the curve of a display (sRGB).
- logarithm-from-a-small-table | Compute a rough logarithm of numbers from 1 to 7 with 16 bits behind the point.
- machine-with-few-states | Run a small state machine over a text, one step for each byte.
- many-multiples-of-one-point | Multiply one point of a curve by many secret numbers.
- method-of-an-object-by-class-and-name | Find the function for a class and a method name, where a class inherits from its parents.
- packed-half-byte-counters | Merge two arrays of 4-bit counters, two in each byte, by the larger value of each pair.
- pitch-in-octaves-to-a-frequency | Turn a pitch in octaves into a frequency, a constant times two to the power of the pitch.
- pixels-in-interleaved-order-to-rows | Write a picture out row by row that is stored with the bits of x and y interleaved.
- pixels-through-a-palette | Draw pictures whose pixels are numbers in a palette of 5-bit colours that may change between pictures.
- register-picked-by-its-number | Read or write the field that a small number names, some of them through a mask; some numbers name nothing.
- rotation-factors-from-a-table | Read the cosine and sine of i/n of a turn from tables, as a Fourier transform does.
- row-made-longer-with-mirrored-weights | Make a row 2, 4 or 8 times longer; each output is a sum over 5 inputs, and the weights of the phases are mirrored.
- short-codes-turned-around | Turn codes of 1 to 15 bits around, so that the last bit comes first, for a list of codes with their lengths.
- signal-moved-to-another-frequency | Multiply each complex sample by the cosine and sine of a phase that grows by a fixed step.
- sine-and-cosine-of-small-angles | The sine and the cosine of angles in 64-bit floats that nearly always lie within an eighth of a turn.
- size-of-n-values-at-a-level | The packed size in bits of n values at a level, where a level packs plain bits, or three or five values together with some bits more.
- sparse-table-of-states | Look up the next state of a scanner in a table of 16-bit numbers for 365 states and 98 kinds of characters; most cells are 0 or repeat.
- square-of-a-binary-polynomial | Square a polynomial of 128 bits over 0 and 1 (addition is XOR), modulo x^128 + x^7 + x^2 + x + 1.
- square-root-of-64-bit-numbers | Compute the rounded-down square root of whole numbers of 64 bits.
- steep-function-from-a-small-table | Work out a costly function that rises without limit towards zero, for each number of a list.
- stores-of-young-objects-into-old-ones | A garbage collector with generations has to know which old objects refer to young ones, so each store of a reference may have to mark its place.
- strong-image-reduction | Reduce a picture to a quarter of its side or less with a good filter (Lanczos with three lobes).
- sums-limited-to-a-byte | Add a number and limit the result to 0 to 255.
- sums-under-a-changing-ceiling | Add two small numbers and limit the sum to a ceiling that changes now and then.
- table-for-three-kinds-of-state | Look up in a table what happens when three states a, b and c meet; many states behave alike on one of the three axes.
- tone-curve-on-small-integers | Apply a curve that is slow to compute, with powers and cases, to every pixel of a picture with 8, 12 or 16 bits.
- wave-read-at-a-moving-phase | Read one stored cycle of a wave at a place that moves by a constant step for each sample, and blend the two neighbours.
- weights-for-any-fraction | Read a signal between its samples: a sum of 16 or 32 samples whose weights depend on the fraction, for example to change the rate.

Pages in other lists that use a technique of this lens: add-packed-pixels, all-subsets-of-a-mask-in-a-list, all-subsets-of-a-mask-visited, angle-from-a-cosine, angle-of-two-floats, arguments-that-are-mostly-small, binding-strength-of-a-token, bitmaps-of-chosen-versions, bits-each-number-needs, bits-each-small-number-needs, bits-in-another-fixed-order, bits-under-a-fixed-mask, blend-two-integers-by-a-weight, blocks-with-few-values, bonus-for-some-pairs-of-kinds, bytes-as-hexadecimal-with-separators, certificates-of-many-sessions, changed-places-of-a-small-board, check-sum-over-binary-polynomials, class-of-a-character-in-any-script, class-of-an-item-asked-again, class-of-each-sample-by-a-tree, clusters-of-a-text, colour-difference, control-value-read-by-its-name, copy-text-with-rare-escapes, cost-in-bits-of-several-symbols, cost-of-a-block-of-levels, counts-that-give-a-vector-its-number, crc16-of-a-key, cube-root-of-array, cubic-curve-read-at-a-moving-place, curves-for-named-nodes, decimal-text-of-a-number, divide-by-one-run-time-number, doubles-that-are-mostly-whole-as-text, element-of-an-object-by-number, even-or-odd-number-of-bits, evenly-spread-points-scrambled, exponential-line-between-two-levels, exponential-of-array, export-called-through-a-handle, factors-of-every-pass, few-records-for-many-numbers, fields-of-a-tag-byte, filled-slots-in-table-order, filter-whose-setting-glides, first-byte-of-a-class, float-to-table-index, folders-above-sorted-names, fractions-to-half-floats, global-names-of-a-running-program, glow-of-spots-on-a-row, grey-from-colours, half-floats-to-and-from-wide-ones, head-of-a-reply, hexadecimal-text-to-bytes, id-in-one-of-many-packs, imports-of-every-new-instance, integer-with-its-length-in-front, is-this-message-wanted, items-interpolated-from-a-small-grid, log-line-from-its-parts, mostly-zero-bytes-times-a-small-matrix, next-item-of-a-tagged-stream, numbers-of-a-source-map, objects-behind-some-but-not-others, one-record-for-each-set-bit, operations-on-values-of-mixed-types, packed-bits-spread-to-bytes, places-of-the-few-nonzero-values, points-inside-a-polygon, positions-of-matching-slots, power-curve-on-floats, power-with-a-half-exponent, prediction-weighted-by-nearby-errors, present-values-appended-to-an-output, products-of-two-clamped-halves, property-of-a-character, quantise-by-one-run-time-step, random-identifiers-for-each-row, range-of-one-paged-set-into-another, range-that-holds-an-address, ranges-added-first-then-asked, rare-16-bit-characters-of-any-script, rate-lowered-by-a-large-factor, rate-raised-by-a-broken-factor, rate-raised-by-a-power-of-two, reach-along-the-lines-of-a-board, repeat-short-pattern, residuals-into-a-bit-stream, rotate-by-a-secret-amount, rotate-lanes-by-a-count, rough-root-of-whole-numbers, rounds-of-a-table-cipher, rules-that-need-one-name, scattered-cases, score-of-a-count-and-a-length, segment-of-a-curve-made-of-lines, short-blocks-with-codes-of-up-to-15-bits, sine-and-cosine-of-angles, sines-with-rare-large-angles, small-value-of-an-id, soft-limit-on-loud-samples, state-machines-over-a-text, state-table-of-a-pattern, sum-of-many-sine-components, sum-of-terms-with-products-as-weights, table-of-a-prefix-code-made-for-each-block, table-of-multiples-for-one-use, table-of-one-base-with-scale-one, texts-for-known-numbers, tone-of-many-equal-harmonics, two-small-sums-from-tables, two-to-the-power-of-x, undo-premultiplied-alpha, uneven-rectangle-into-tiles, value-for-each-constant, versions-ahead-and-behind, walk-every-chain, weights-of-four-corners, whole-power-with-a-varying-exponent, words-in-front-of-a-sign, zeros-behind-the-last-digit-of-a-text
