# Config kept in each object

Problem: Make many objects from a configuration and read a few of its fields later.

Search words: copy-on-write, prototype

## Versions

- **A**: each object holds a full copy of the configuration
- **B** `envoy-042`: each object holds a counted reference to one shared configuration
- **C** `envoy-039`: each object holds only the two fields that it reads

## Go straight to

- use: many objects are made: **C** (`envoy-039`). Gain over A 282-389x, B 3.7-5.0x.
- use: fields are read; size: about 100 objects: **A**. Gain over B 1.10-1.11x, C 0.97-1.01x.
- use: fields are read; size: about 100,000 objects: **C** (`envoy-039`). Gain over A 1.47-1.73x, B 1.61-1.69x.
- Anything else: **C** (`envoy-039`), the best over all measured cases without special needs. Gain over A 0.99-389x.

## Notes

- If the configuration may change, A and C keep the old values; B sees a change made in the shared object, which then needs a lock or an exchange as a whole.
- The first and the last reference of B are counted with atomic operations: many threads that make objects from one configuration get in each other's way.
