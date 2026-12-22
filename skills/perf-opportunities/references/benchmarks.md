# Head-to-head results (6)

When two techniques optimise the same starting point, both were implemented against the same naive function and timed; the loser has no card. Format: `winner beat loser | shared starting point | measured result`.

- the plain original beat brotli-066 | hash four overlapping 4-byte keys at adjacent positions | one load plus shifts ran at 0.82x to 1.02x natively and 0.65x to 0.76x in the baseline build against four loads, for 1,000 to 1,000,000 bytes and tables of 2^12 and 2^17 entries
- brotli-081 beat brotli-080 | read a million bit fields of mixed widths from a byte stream | as fast as or slower than brotli-081 or a single bit index with one wide load per field in every tested case; up to 2.3x slower than the bit index when the widths were known beforehand
- the plain original beat kfr-029 | fill a buffer with uniform random floats | 1.1-1.9x slower than the scalar generator, n=64..1M, SSE2 and AVX2; eight jump-ahead lanes gave the same numbers up to 2.7x faster
- dolphin-097 beat dolphin-088 | expand 8-bit intensity bytes to 32-bit RGBA pixels | unpack 2.0-2.3x faster than broadcast+mask, n=64..1M px, SSE2
- snes9x-159 beat melonds-029 | blend two packed RGB565 pixels with integer weights | R|B+G two multiplies 1.24-1.38x faster than three masked multiplies, n=64..1M, SSE2 and AVX-512 builds
- folly-130 beat onetbb-048 | queue with many producers and many consumers | eight ticketed lanes ran at 0.42x to 0.84x of one ring with tickets and a turn number per slot, 2 to 8 threads
