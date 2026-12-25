# Spectrum after each new sample

Problem: Know the spectrum of the last 64 to 1,024 samples while new samples arrive one by one.

Search words: sliding dft, fft, recursive filter, goertzel

## Versions

- **A**: the sum that defines each frequency is worked out anew for the whole window
- **B**: a fast transform of the whole window each time the spectrum is wanted
- **C** `csound-095` + `duckdb-014`: for each sample, each frequency gets the new sample minus the one that leaves and is turned by a fixed angle
- **D** `csound-095` + `duckdb-014` + `kfr-004`: the same, and after each sample one frequency is worked out anew from the window
- **E** `csound-095` + `duckdb-014`: as C; each step also makes the old values a little smaller, so errors fade. Not exact.
- **F** `csound-095` + `duckdb-014`: as C, with 64-bit floats

## Go straight to

- use: the spectrum is wanted after each sample, or after each 16: **C** (`csound-095` + `duckdb-014`). Gain over A 13-254x, B 1.30-77x, D 6.7-26x, E 1.00-1.01x, F 1.24-1.94x.
- use: the spectrum is wanted once for each quarter of a window of 256 samples or more: **B**. Gain over A 39-40x, C 1.09-6.1x, D 21-76x, E 1.06-6.1x, F 1.87-12x.
- Anything else: **C** (`csound-095` + `duckdb-014`), the best over all measured cases without special needs. Gain over A 13-254x.

## Notes

- See the path `total-over-a-long-moving-window` if only the sum of the window is wanted.
- In C, E and F an infinite or missing sample stays in the sums for ever. Test the samples, or start anew from a transform.
- Errors in C were a few parts in a million of the window after 100,000 samples. For streams that never end, take F or start anew from a transform now and then.
- The program does not turn the window into a softer shape. In C to F that is done afterwards, from neighbouring frequencies.
- The fast transform of B is a plain one. A tuned library makes B quicker and moves the border towards it.
- Not exactly the same result: within the error of 32-bit sums, which grows slowly in C and stays bounded in D; E is about one percent off by design.
