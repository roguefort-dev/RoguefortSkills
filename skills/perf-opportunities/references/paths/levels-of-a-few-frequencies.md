# Levels of a few frequencies

Problem: Find how strong each of a few known frequencies is in a block of real samples.

Search words: goertzel, dft, frequency, sine, tone detection

## Versions

- **A**: the whole block goes through a complex transform, and the wanted places are read
- **B** `kfr-053`: the samples are taken as half as many complex numbers; a transform of half the length, then only the wanted places are separated
- **C**: the samples are multiplied by a stored cosine and a stored sine of each frequency and added up
- **D** `kfr-057`: a recurrence for one frequency after the other, in 32 bits: the last two values and one stored cosine give the next value. Not if a wanted frequency has only a few turns in a long block.
- **E** `kfr-057`: the same recurrence in 64 bits
- **F** `kfr-057`: the recurrence for up to 64 frequencies side by side, in 32 bits. Not if a wanted frequency has only a few turns in a long block.
- **G** `kfr-057`: the recurrence for up to 32 frequencies side by side, in 64 bits

## Go straight to

- size: one frequency: **C**. Gain over A 12-27x, B 6.3-13x, D 8.7-24x, E 8.8-24x, F 9.7-24x, G 9.7-24x.
- size: 8 frequencies in a block of 256 samples: **C**. Gain over A 1.74-2.9x, B 0.92-1.67x, D 9.8-19x, E 9.8-19x, F 1.33-2.7x, G 1.70-2.7x.
- size: 8 frequencies in a block of 1,024 samples or more: **C**. Gain over A 2.4-3.1x, B 1.19-1.54x, D 13-21x, E 13-21x, F 1.64-2.8x, G 1.77-2.8x.
- size: 64 frequencies: **B** (`kfr-053`). Gain over A 1.37-2.1x, C 3.4-6.2x, D 61-91x, E 61-90x, F 1.64-4.2x, G 3.5-8.6x.
- use: a small error counts more than the time (fewest billionths of the sum): **E** (`kfr-057`). Gain over A 5.6-15x, B 4.5-14x, C 5.0-46x, D 122-29982031x, F 122-29982031x, G 1.00x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.23-27x. Slower than A in "256 samples, 64 frequencies" (compiled for plain x86-64).

## Notes

- See the path `small-transform-of-any-length` if all frequencies of a short list are wanted.
- Memory for each sample of the block: C 8 bytes for each frequency, B 12 bytes and A 24 whatever the number of frequencies, D to G none. So C needs less than B for one frequency and more from two on. If neither has room, take G.
- The transforms need a block whose length is a power of two and frequencies that make whole turns in it. C to G take any length and any frequency.
- D to G need no stored block: they can take each sample when it comes and then forget it. This use was not timed.
- The recurrence was slower than the transform of half the length in every case, also for one frequency in a long block.
- Not exactly the same result: within rounding; D and F lose most digits for frequencies of a few turns in blocks of a thousand samples and more.
