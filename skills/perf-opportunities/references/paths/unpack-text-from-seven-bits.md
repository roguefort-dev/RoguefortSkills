# Unpack text from seven bits

Problem: Turn a text that is stored with 7 bits for each character back into bytes.

Search words: gsm, sms, pdep, septet, swar

## Versions

- **A**: one character at a time from a small store of bits
- **B** `dragonfly-116` + `meshopt-051`: a word of 7 bytes at a time; three steps of masks and shifts open the gaps. Not if up to 16 bytes behind the packed text and the output cannot be read and written.
- **C** `dragonfly-116` + `ppsspp-186`: the bit deposit instruction for each word. Needs BMI2. Not if up to 16 bytes behind the packed text and the output cannot be read and written.
- **D** `dragonfly-116` + `meshopt-051`: 16 characters at a time: a byte shuffle, then the three steps. Not if up to 16 bytes behind the packed text and the output cannot be read and written.

## Go straight to

- size: any: **C** (`dragonfly-116` + `ppsspp-186`). Gain over A 3.5-19x, B 1.08-2.1x, D 1.10-1.62x.
  - On a processor without BMI2: **D** (`dragonfly-116` + `meshopt-051`). Gain over A 2.9-12x, B 0.98-1.66x.
    - If up to 16 bytes behind the packed text and the output cannot be read and written: **A**.

## Notes

- See the path `pack-text-to-seven-bits` for storing the text.
- On AMD processors before Zen 3 the bit deposit instruction is slow.
- D needs SSSE3, which x86 processors have had since about 2006 to 2011.
