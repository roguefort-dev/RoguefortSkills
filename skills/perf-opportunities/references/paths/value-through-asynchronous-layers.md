# Value through asynchronous layers

Problem: Pass a value of 32 to 512 bytes through four layers of a library to the function that uses it.

Search words: reference, memcpy, generic

## Versions

- **A**: each layer takes the value and moves it on to the next one
- **B** `seastar-101`: the value stays in one place, and the layers pass a reference

## Go straight to

- size: any: **B** (`seastar-101`). Gain over A 6.6-16x.

## Notes

- The place of the value must live until the last layer is done. If the caller can go away while a layer waits, move the value once into the state that stays.
- Measured with plain nested calls, without a queue or a wait.
