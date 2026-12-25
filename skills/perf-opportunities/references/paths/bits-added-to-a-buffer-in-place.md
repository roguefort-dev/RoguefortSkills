# Bits added to a buffer in place

Problem: Pack small fields of bits into a buffer that is used again for each message.

Search words: bit writer, bit stream, bit field, encoder

## Versions

- **A**: the whole buffer is cleared before each message; a loop adds the field with OR, one bit at a time
- **B** `speexdsp-015`: no clearing in front; each byte is set to zero when the loop over the bits reaches it
- **C**: the whole buffer is cleared, and each step adds as many bits as the byte still has room for
- **D**: the same pieces, but the buffer is cleared only as far as the last message reached
- **E** `speexdsp-015`: the same pieces, and each byte is set to zero when it is reached
- **F** `ffmpeg-260`: bits gather in a 64-bit register, which is stored when it is full
- **G** `zlibng-058`: the whole register is stored after every field, and the place moves on by the full bytes

## Go straight to

- size: fields of up to 24 bits: **G** (`zlibng-058`). Gain over A 9.4-37x, B 7.2-12x, C 4.3-32x, D 4.4-6.6x, E 4.3-6.8x, F 1.14-1.62x.
- size: nearly all fields have only 1 to 3 bits: **F** (`ffmpeg-260`). Gain over A 7.1-9.1x, B 7.4-8.3x, C 3.5-4.0x, D 3.3-3.8x, E 4.4-4.6x, G 1.59-1.84x.
- Anything else: **G** (`zlibng-058`), the best over all measured cases without special needs. Gain over A 4.5-37x.

## Notes

- See the path `stream-behind-a-partial-byte` if whole bytes are appended behind a partly used byte.
- See the path `residuals-into-a-bit-stream` if the fields are codes for small differences.
- See the path `codes-of-zeros-and-low-bits-written` if each number is written as a run of zeros, a one and k low bits.
- See the path `pack-groups-with-shared-codes` if several fields always come together, so that they can be merged before the write.
- F and G write up to 8 bytes at a time: the buffer needs that much room behind its end, and nothing valid may lie there.
- The rest of the register must be written at the end of the message.
- A field must have no bits above its width, or they spoil the fields before it: mask it if it can.
