# Sparse word packing

Problem: Store 8-byte words that contain many zero bytes in fewer bytes, and read them back.

Search words: zero suppression, capnproto, bitmask, pext, compression

## Versions

- **A** `highway-028`: a byte for each word says which of its bytes are not zero; those follow. Each byte is written, and the place moves on only if it is not zero
- **B** `capnp-074` + `highway-028`: the same; behind a word that is all zero stands a count of further zero words, and behind a word without a zero byte a count of further words that are copied whole

## Go straight to

- use: the time counts; shape: long stretches of zero words, or of words with hardly a zero byte: **B** (`capnp-074` + `highway-028`). Gain over A 1.25-71x.
- use: the time counts; shape: zero bytes scattered over all words, or zero and full words by turns: **A** (`highway-028`). Gain over B 0.93-1.55x.
- use: the size counts; shape: long stretches of zero words, or of words with hardly a zero byte (fewest of the original size): **B** (`capnp-074` + `highway-028`). Gain over A 1.12-125x.
- use: the size counts; shape: zero bytes scattered over all words, or zero and full words by turns (fewest of the original size): **A** (`highway-028`). Gain over B 1.00-1.20x.
- Anything else: **B** (`capnp-074` + `highway-028`), the best over all measured cases without special needs. Gain over A 0.65-71x. Slower than A in "131,072 words of 8 bytes, zero and full words by turns, encode" (compiled for plain x86-64).

## Notes

- The two forms are not the same bytes. Writer and reader must agree.
- Both readers trust their input and read one byte past its end. For data from strangers test counts and lengths, and leave room behind the input.
