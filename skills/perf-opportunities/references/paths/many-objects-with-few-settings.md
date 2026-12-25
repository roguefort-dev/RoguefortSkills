# Many objects with few settings

Problem: Each of many objects holds changing state and is used with settings, of which only a few different sets exist, as in rate meters.

Search words: flyweight, token bucket, shared config, hot cold split

## Versions

- **A**: the settings stand in each object beside its state, 56 bytes together
- **B** `envoy-042`: the object holds its state and a pointer to shared settings, 32 bytes
- **C**: the object holds its state and the number of its settings in a table, 24 bytes
- **D** `envoy-042`: the object holds only its state; the caller brings the number of the settings, 24 bytes. Not if the caller does not know which settings belong to the object.

## Go straight to

- shape: a few different settings for all objects: **B** (`envoy-042`). Gain over A 1.05-1.41x, C 1.00-1.13x, D 0.87-1.02x. Slower than D in "a million meters, 8 different settings" (compiled with AVX-512).
- shape: nearly every object has settings of its own: **A**. Gain over B 1.10-1.73x, C 1.13-1.86x, D 0.95-1.09x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `config-kept-in-each-object` if the making of the objects counts and the settings are seldom read.
- All settings were read at each use. If only one or two of them are read, or seldom, less speaks for keeping them in the object.
- A change of shared settings changes all objects that use them; one object with a different value needs a new set.
