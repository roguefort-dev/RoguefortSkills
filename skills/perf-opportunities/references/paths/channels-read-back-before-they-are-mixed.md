# Channels read back before they are mixed

Problem: A graphics processor computes many channels of sound, and the host needs their sum as one channel of 16-bit numbers.

Search words: readback, mixdown, audio bus

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: all channels are read back as 32-bit floats; for each sample the host adds over all channels
- **B**: the same transfer, but the host adds channel after channel in short blocks of samples
- **C** `duckstation-009`: the device packs every channel to 16 bits, the host adds the channels
- **D** `duckstation-009`: the device adds the channels and packs the sum; one channel is read back

## Go straight to

- shape: many channels (64): **D** (`duckstation-009`). Gain over A 6.5-79x, B 1.21-8.1x, C 1.11-5.1x.
- shape: two channels of a few hundred samples: **A**. Gain over C 0.98x, D 1.02x.
- Anything else: **D** (`duckstation-009`), the best over all measured cases without special needs. Gain over A 0.98-79x.

## Notes

- Rounding each channel to 16 bits before the sum, as C does, adds an error for each channel; D rounds once.
- Not exactly the same result: within the rounding of the sum.
