# Head-to-head results (8)

When two techniques optimise the same starting point, both were implemented against the same naive function and timed; the loser has no card. Format: `winner beat loser | shared starting point | measured result`.

- the plain original beat brotli-066 | hash four overlapping 4-byte keys at adjacent positions | one load plus shifts ran at 0.82x to 1.02x natively and 0.65x to 0.76x in the baseline build against four loads, for 1,000 to 1,000,000 bytes and tables of 2^12 and 2^17 entries
- brotli-081 beat brotli-080 | read a million bit fields of mixed widths from a byte stream | as fast as or slower than brotli-081 or a single bit index with one wide load per field in every tested case; up to 2.3x slower than the bit index when the widths were known beforehand
- mimalloc-028 beat capnp-023 | reduce a hash by a divisor from a short run-time list | stored reciprocal 1.35-1.6x faster per 32-bit reduction and 1.6-7x on 64-bit hashes, 1.1-3x in whole table lookups; the compiler merged the plain switch into a division; stable, run-wise and random sizes, both builds
- the plain original beat capnp-025 | check that an untrusted offset and then the size of the object behind it stay inside a block | the clamped offset ran at 0.79-1.16x of two plain tests and made the code 9-11% smaller; joining both tests or carrying a failure flag was as fast and as small or smaller; blocks of 256 bytes and 1 MB, 0, 5 and 50% bad offsets, both builds
- the plain original beat kfr-029 | fill a buffer with uniform random floats | 1.1-1.9x slower than the scalar generator, n=64..1M, SSE2 and AVX2; eight jump-ahead lanes gave the same numbers up to 2.7x faster
- dolphin-097 beat dolphin-088 | expand 8-bit intensity bytes to 32-bit RGBA pixels | unpack 2.0-2.3x faster than broadcast+mask, n=64..1M px, SSE2
- snes9x-159 beat melonds-029 | blend two packed RGB565 pixels with integer weights | R|B+G two multiplies 1.24-1.38x faster than three masked multiplies, n=64..1M, SSE2 and AVX-512 builds
- folly-130 beat onetbb-048 | queue with many producers and many consumers | eight ticketed lanes ran at 0.42x to 0.84x of one ring with tickets and a turn number per slot, 2 to 8 threads
