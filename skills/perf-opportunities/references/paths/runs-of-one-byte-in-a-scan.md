# Runs of one byte in a scan

Problem: Go through a text and report at each place which of some strings of up to 16 bytes end there; the text can have long runs of one byte.

Search words: multi-pattern, teddy, rolling hash, regex, flood

## Versions

- **A**: the full work at each place
- **B** `lz4-007`: at some places the length of the run of equal bytes is measured; the distance between these places doubles up to 4,096. In a run longer than 32 the work is done for the first 16 places, and the answer for the rest is known
- **C** `lz4-007`: the same, but the run is measured at least every 32 places
- **D** `lz4-007`: at each place 8 bytes are compared with the 8 one place further; if they are equal, the run is measured
- **E** `ffmpeg-025`: equal bytes are counted while they go by; after 16 of them the end of the run is looked for at once

## Go straight to

- shape: text or random bytes without runs: **A**. Gain over B 1.13-1.23x, C 1.13-1.23x, D 1.21-1.43x, E 1.45-1.58x.
- shape: runs of about 20 bytes: **E** (`ffmpeg-025`). Gain over A 1.35-1.49x, B 1.49-1.76x, C 1.31-1.41x, D 1.05-1.09x.
- shape: runs of a hundred bytes or more, also between stretches of text, or one byte only: **D** (`lz4-007`). Gain over A 2.5-24x, B 0.95-4.7x, C 0.97-1.09x, E 0.75-1.16x. Slower than E in "x only, in no string, 65536 B" (compiled for plain x86-64).
- Anything else: **D** (`lz4-007`), the best over all measured cases without special needs. Gain over A 0.70-24x. Slower than A in "random bytes, 65536 B" (compiled with AVX-512).

## Notes

- See the path `repeats-of-the-last-value-decoded` to write runs and not to find them.
- See the path `candidates-whose-answer-is-not-needed` if the candidates come from normal text, but few rules wait for them.
- See the path `many-strings-in-a-text` if the text has no long runs of one byte.
- It works because nothing new can happen in a run once it is longer than the longest string. Another kind of scan needs the same proof.
- B can miss runs of a hundred bytes in a long text, since its probes are far apart by then. It still gives the right result.
- With one byte repeated for long, the time of A changed a lot from run to run in the plain build. The others were ahead of it in every run.
