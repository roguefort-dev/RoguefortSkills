# Problems: lookup-tables (50)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- base64-text-decoded-over-itself | Decode a Base64 text into bytes and find wrong characters; the text itself is no longer needed.
- best-split-of-a-list-by-a-costly-score | Find the cuts of a sorted list into eight parts with the smallest total cost; the cost of a part holds powers of its size and of a length. | dynamic programming, cost model, sah
- bright-colours-in-32-bits | Keep three non-negative colour values with a wide range in four to six bytes. | hdr, rgbe, shared exponent, half float
- codes-in-counting-order-turned-around | Make the codes of a prefix code from a list of lengths, with each code turned around so that its last bit comes first. | huffman, canonical, bit reversal, deflate
- colour-of-a-temperature | Work out three smooth curves (the colour of a glowing body) for one temperature or a list of them. | blackbody, curve fit
- colours-of-five-bits-to-bytes | Turn pixels with 5 bits for each channel into pixels with a byte for each channel. | rgb565, palette, rgb555
- correct-one-bit-error | Correct one wrong bit in a code word of 64 data bits and 8 check bits, and report words with two wrong bits. | hamming, ecc, syndrome, parity
- cost-of-many-equal-decisions | Add up what a number written as a run of ones and a zero costs under a chance that adapts after each bit. | rate-distortion, cabac, unary, entropy
- cost-table-for-all-bit-patterns | Fill a table with the cost of every number of n bits, where each bit has its own cost for 0 and for 1. | prefix code, bit cost
- costs-asked-by-bit-pattern | Get the summed cost of the bits of many numbers, for costs that change after a while, so that a table must be built again. | prefix code, bit cost
- dim-packed-pixels | Scale an image of 5-6-5 bit pixels by a brightness. | rgb, rgb565
- direction-of-gradient-vectors | Turn pairs of signed whole numbers x and y into an angle in 256 steps of a turn. | atan2, octant
- factors-from-a-table-or-computed | A compute kernel multiplies every number of a list by a power of a root of unity, as between two passes of a Fourier transform. (graphics card) | twiddle, sine table, sincos, fft
- few-addresses-that-have-a-handler | Ask at every read whether its address has a handler (a patch, a watch, a device), when only a few addresses have one. | breakpoint, page table, watchpoint, bloom filter
- functions-from-small-tables | Compute a rough e^-x for whole numbers with 16 bits behind the point. | exponential, log2, decay
- gains-between-two-speakers | Compute the cosine and the sine of one angle between 0 and a quarter turn, as gains for two speakers. | pan, equal power, sincos, quarter wave
- handler-for-address | Find for each address of an emulated machine the memory or the device that belongs to it, and read there. | memory map, page table, mmio, emulation
- integer-square-root | Compute the rounded-down square root of whole numbers of up to 32 bits. | isqrt, newton, floating point, clz
- inverse-of-a-falloff | Turn random numbers into distances by inverting a falloff that is the sum of two exponentials, where r is wanted for a given u = 1 - exp(-r) / 4 - 3 * exp(-r / 3) / 4. | inverse cdf, importance sampling, subsurface, closed form
- largest-level-that-fits | Given n values and a limit in bits, find the largest level whose packed size stays within the limit, or report that none does. | square root, log2, closed form
- light-to-display-bytes | Turn linear light, as 32-bit numbers from 0 to 1, into bytes with the curve of a display (sRGB). | gamma, power
- logarithm-from-a-small-table | Compute a rough logarithm of numbers from 1 to 7 with 16 bits behind the point. | log2, bit scan, fixed point
- machine-with-few-states | Run a small state machine over a text, one step for each byte. | dfa, automaton
- many-multiples-of-one-point | Multiply one point of a curve by many secret numbers. | scalar multiplication, elliptic curve, comb, window
- method-of-an-object-by-class-and-name | Find the function for a class and a method name, where a class inherits from its parents. | method cache, inheritance
- packed-half-byte-counters | Merge two arrays of 4-bit counters, two in each byte, by the larger value of each pair. | count-min sketch, nibble, hyperloglog
- pitch-in-octaves-to-a-frequency | Turn a pitch in octaves into a frequency, a constant times two to the power of the pitch. | exp2, midi, oscillator, synth
- pixels-in-interleaved-order-to-rows | Write a picture out row by row that is stored with the bits of x and y interleaved. | morton, z-order, swizzle, tile, texture
- pixels-through-a-palette | Draw pictures whose pixels are numbers in a palette of 5-bit colours that may change between pictures. | sprite, invalidation
- port-changed-until-a-hash-fits | Change the port in an address so that the last 7 bits of its hash become a wanted number; the hash is made of exclusive ors only. | toeplitz, rss, linear hash, collision, nat
- powers-of-one-factor-for-a-butterfly | Each lane of a transform kernel needs the powers one to seven of a complex factor for a butterfly of radix 8. (graphics card) | twiddle, sincos, fft
- register-picked-by-its-number | Read or write the field that a small number names, some of them through a mask; some numbers name nothing. | register file, mmio, emulation
- rotation-factors-from-a-table | Read the cosine and sine of i/n of a turn from tables, as a Fourier transform does. | fft, twiddle, symmetry, octant, quarter wave
- row-made-longer-with-mirrored-weights | Make a row 2, 4 or 8 times longer; each output is a sum over 5 inputs, and the weights of the phases are mirrored. | upsample, polyphase, interpolation, symmetric, fir
- short-codes-turned-around | Turn codes of 1 to 15 bits around, so that the last bit comes first, for a list of codes with their lengths. | bit reversal, huffman, canonical, deflate
- signal-moved-to-another-frequency | Multiply each complex sample by the cosine and sine of a phase that grows by a fixed step. | mixer, nco, frequency shift, recurrence, rotation
- sine-and-cosine-of-small-angles | The sine and the cosine of angles in 64-bit floats that nearly always lie within an eighth of a turn. | sincos, small angle, trigonometry
- size-of-n-values-at-a-level | The packed size in bits of n values at a level, where a level packs plain bits, or three or five values together with some bits more. | trit, quint, bise, astc
- sparse-table-of-states | Look up the next state of a scanner in a table of 16-bit numbers for 365 states and 98 kinds of characters; most cells are 0 or repeat. | dfa, lexer, transposed, compressed table
- square-of-a-binary-polynomial | Square a polynomial of 128 bits over 0 and 1 (addition is XOR), modulo x^128 + x^7 + x^2 + x + 1. | ghash, carry-less, pclmul, galois field, reduction
- square-root-of-64-bit-numbers | Compute the rounded-down square root of whole numbers of 64 bits. | isqrt, floating point, newton, clz
- steep-function-from-a-small-table | Work out a costly function that rises without limit towards zero, for each number of a list. | logarithm, singularity, approximation, log2
- stores-of-young-objects-into-old-ones | A garbage collector with generations has to know which old objects refer to young ones, so each store of a reference may have to mark its place. | write barrier, generational, card table, remembered set
- strong-image-reduction | Reduce a picture to a quarter of its side or less with a good filter (Lanczos with three lobes). | box filter, reducing gap, resample, convolution
- sums-limited-to-a-byte | Add a number and limit the result to 0 to 255. | clamp, saturating, packuswb, residual
- sums-under-a-changing-ceiling | Add two small numbers and limit the sum to a ceiling that changes now and then. | clamp, saturating, min/max, conditional move, hdr
- table-for-three-kinds-of-state | Look up in a table what happens when three states a, b and c meet; many states behave alike on one of the three axes. | dfa, equivalence class, table compression, 3d array
- tone-curve-on-small-integers | Apply a curve that is slow to compute, with powers and cases, to every pixel of a picture with 8, 12 or 16 bits. | interpolation, tone mapping, gamma, transfer function
- wave-read-at-a-moving-phase | Read one stored cycle of a wave at a place that moves by a constant step for each sample, and blend the two neighbours. | wavetable, phase accumulator, linear interpolation
- weights-for-any-fraction | Read a signal between its samples: a sum of 16 or 32 samples whose weights depend on the fraction, for example to change the rate. | sinc, resample, polyphase, fir, interpolation

Pages in other lists that use a technique of this lens: 138. The lines of ../../index/lookup-tables.md name them.
