# Voices added into one output

Problem: Add the blocks of many voices into one output; each voice is called through a pointer.

Search words: polyphony, mixer, audio, virtual call

## Versions

- **A**: each voice writes into a buffer of its own; at the end all buffers are added
- **B** `supercollider-068`: all voices write into one shared buffer; after each voice a second loop adds it to the output
- **C** `kfr-009`: four voices write into four buffers; then one loop adds the four to the output. Not exact.
- **D** `haproxy-070`: the output is cleared, and each voice adds its samples to it while it makes them. Not if the code of a voice can only write a block, not add to one.
- **E** `haproxy-070`: the same, but the first voice writes its samples, so nothing has to be cleared. Not if the code of a voice can only write a block, not add to one.

## Go straight to

- use: voices that calculate, or calculating and stored ones by turns (0.3 to 1.2 ns for each sample): **B** (`supercollider-068`). Gain over A 0.93-1.21x, C 0.88-1.10x, D 0.87-1.04x, E 0.78-1.04x. Slower than C in "64 both by turns, blocks of 16" (compiled for plain x86-64), D in "64 both by turns, blocks of 1024" (compiled for plain x86-64), E in "4 both by turns, blocks of 16" (compiled with AVX-512).
- use: all voices only copy stored sounds: **E** (`haproxy-070`). Gain over A 1.39-2.5x, B 1.30-1.88x, C 1.05-2.2x, D 0.98-1.28x.
  - If the code of a voice can only write a block, not add to one: **C** (`kfr-009`). Gain over A 1.07-2.0x, B 0.87-1.39x. Slower than B in "4 stored sounds, blocks of 1024" (compiled with AVX-512).
    - If the result must be exact: **B** (`supercollider-068`). Gain over A 0.97-1.46x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `voices-mixed-by-threads-into-one-bus` if several threads make the voices.
- Measured with 4, 64 and 1,000 voices and blocks of 16, 64 and 1,024 samples.
- With voices that calculate all versions lie within 1.4 times of each other. With blocks of 16 and 64 or more voices C was 1.02 to 1.13 times as fast as D and E there.
- E is ahead of D only with few voices: 1.08 to 1.28 times with 4 stored sounds.
- Not exactly the same result: within the rounding of real numbers: C adds four voices to each other before it adds them to the output, the others add one after the other.
