# Tone of many equal harmonics

Problem: Compute a tone that is the sum of n cosines of equal strength at 1, 2, 3 .. n times the base frequency, sample by sample.

Search words: blit, dirichlet, closed form, band-limited, oscillator

## Versions

- **A**: a library cosine for each harmonic of each sample
- **B** `kfr-027`: one library cosine for each sample; the next harmonic follows from the last two by a multiplication and a subtraction
- **C** `kfr-027`: the same for eight samples at a time in lanes
- **D** `supercollider-002`: the sum as the quotient of two sines from the library; near the zero of the lower one the peak value n is put in. Not if errors near the peak are not allowed: they grow with the number of harmonics, to 2.6 in 100 of the peak with 400.
- **E** `supercollider-002`: the same quotient, but near the zero a short series is used in place of the peak value
- **F** `supercollider-002` + `pffft-005`: the quotient with both sines from one table, read by a phase that wraps by itself. Not if errors near the peak are not allowed: they grow with the number of harmonics, to 2.6 in 100 of the peak with 400.
- **G** `supercollider-002` + `pffft-005`: the same, but the reciprocal of the lower sine comes from a table too, with a mark near its zeros. Not if errors near the peak are not allowed: they grow with the number of harmonics, to 2.6 in 100 of the peak with 400.

## Go straight to

- size: a handful of harmonics: **F** (`supercollider-002` + `pffft-005`). Gain over A 9.1-9.2x, B 3.9x, C 2.8-3.0x, D 5.0x, E 5.0-5.1x, G 1.07x.
  - If errors near the peak are not allowed: they grow with the number of harmonics, to 2.6 in 100 of the peak with 400: **C** (`kfr-027`). Gain over A 3.1-3.3x, B 1.30-1.41x, E 1.65-1.83x.
- size: 50 harmonics or more: **F** (`supercollider-002` + `pffft-005`). Gain over A 125-993x, B 30-282x, C 7.0-38x, D 5.8-6.2x, E 5.7-6.2x, G 1.04-1.13x.
  - If errors near the peak are not allowed: they grow with the number of harmonics, to 2.6 in 100 of the peak with 400: **E** (`supercollider-002`). Gain over A 22-175x, B 5.1-50x, C 1.21-6.7x.
- Anything else: **E** (`supercollider-002`), the best over all measured cases without special needs. Gain over A 1.79-175x.

## Notes

- See the path `sum-of-many-sine-components` if each wave has its own frequency and strength.
- The largest errors of D, F and G were within 1 in 1,000 of the peak with up to 50 harmonics, and 2.6 in 100 with 400.
- When the number of harmonics changes, fade from the old sum to the new one, or a click is heard.
- The highest harmonic must stay below half of the sample rate.
- Count the harmonics with a floating-point number. A whole number that was turned into one in every step made A take twice as long in the build with AVX-512.
- Not exactly the same result: within 1 in 10,000 of the peak, unless a version is marked.
