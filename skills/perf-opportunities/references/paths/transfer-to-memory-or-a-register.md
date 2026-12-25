# Transfer to memory or a register

Problem: Copy a block of 64 to 2,000 bytes to an address that is either plain memory or a register of a device.

Search words: mmio, memcpy, emulation

## Versions

- **A**: the address is looked at for each byte, and the byte goes through the function for that range
- **B** `snes9x-139`: the range is tested once; then memory gets one copy, and a register a loop of its own

## Go straight to

- size: 64 to 2,000 bytes: **B** (`snes9x-139`). Gain over A 15-16x.

## Notes

- See the path `handler-for-address` if single bytes or words are read at changing addresses.
- If the block runs over the border of a range, the loop for each byte is still needed.
- Writes that change what lies behind an address during the transfer need that loop too.
