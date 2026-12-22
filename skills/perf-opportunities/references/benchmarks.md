# Head-to-head results (2)

When two techniques optimise the same starting point, both were implemented against the same naive function and timed; the loser has no card. Format: `winner beat loser | shared starting point | measured result`.

- dolphin-097 beat dolphin-088 | expand 8-bit intensity bytes to 32-bit RGBA pixels | unpack 2.0-2.3x faster than broadcast+mask, n=64..1M px, SSE2
- snes9x-159 beat melonds-029 | blend two packed RGB565 pixels with integer weights | R|B+G two multiplies 1.24-1.38x faster than three masked multiplies, n=64..1M, SSE2 and AVX-512 builds
