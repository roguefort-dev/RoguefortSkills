# Implementation chosen by its properties

Problem: Among many implementations, find those with a certain property and create them.

Search words: factory, registry, plugin, metadata

## Versions

- **A**: an object of each kind is created and asked
- **B** `caffeine-021`: the properties stand beside the constructors; only the chosen kinds are created
- **C** `aeron-058`: an object of each kind is created and asked, but its table is made at the first use

## Go straight to

- size: tables of up to about 1,000 numbers in each object: **B** (`caffeine-021`). Gain over A 1.94-12x, C 1.18-6.5x.
- size: tables of 100,000 numbers in each object: **C** (`aeron-058`). Gain over A 1.27-29x, B 1.00-1.53x.
- Anything else: **B** (`caffeine-021`), the best over all measured cases without special needs. Gain over A 1.27-19x.
