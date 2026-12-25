# Grains that end at different times

Problem: Mix all sounds that play now; sounds begin and end at different times.

Search words: voice, swap-remove, linked list, active list

## Versions

- **A**: a pool of 512 places; the flag of every place is looked at
- **B** `aeron-006`: the sounds lie in a dense list; the last one is copied over the one that ended. Not if others keep the place or the address of a sound.
- **C** `aeron-006`: the list is packed once after the pass, only if a sound ended; the order is kept. Not if others keep the place or the address of a sound.
- **D** `melonds-006`: a mask with a bit for each place in use; only set bits are visited
- **E**: a dense list of the numbers of the places in use; the last number is moved into the hole
- **F**: a linked list through the places in use

## Go straight to

- size: up to about 60 of 512 places in use: **F**. Gain over A 1.11-4.3x, B 0.95-1.04x, C 0.94-1.07x, D 1.00-1.14x, E 1.04-1.15x.
- size: about 400 of 512 places in use: **A**. Gain over B 0.96-0.99x, C 0.95-1.01x, D 0.98-1.09x, E 1.01-1.10x, F 0.93-0.99x.
- Anything else: **F**, the best over all measured cases without special needs. Gain over A 1.01-4.3x.

## Notes

- Measured with whole numbers.
- Not exactly the same result: within the last bits if the samples are floats, because the sounds are added in another order; the same for whole numbers.
