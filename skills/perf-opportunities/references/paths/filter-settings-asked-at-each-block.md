# Filter settings asked at each block

Problem: A resonator needs two factors that are worked out from its settings; the settings seldom change, but could before each block.

Search words: coefficient, sincos, biquad, dirty

## Versions

- **A**: the factors are worked out with exponential and cosine at the start of each block
- **B** `ppsspp-144`: the settings of the last time are kept; the factors are worked out again only if one differs
- **C** `ppsspp-094` + `mgba-083`: whoever writes a setting sets a flag; the factors are worked out if the flag is set
- **D** `ppsspp-094` + `mgba-083` + `ppsspp-144`: a flag, and if it is set, the settings are compared
- **E**: a table with 256 places for all voices keeps factors, found by a hash of the settings. Not if the voices do not share a few settings.
- **F** `cmsisdsp-028` + `volk-049`: the factors are worked out for each block, but with short polynomials. Not exact.

## Go straight to

- hits: up to about a third of the settings are written between two blocks: **B** (`ppsspp-144`). Gain over A 1.07-1.53x, C 0.97-1.07x, D 0.97-1.00x, E 1.03-1.59x, F 1.09-1.79x.
- hits: all settings are written before each block: **A**. Gain over B 0.98-0.99x, C 1.00-1.01x, D 1.00-1.01x, E 1.01-1.03x, F 1.02-1.14x.
- Anything else: **B** (`ppsspp-144`), the best over all measured cases without special needs. Gain over A 1.01-1.53x.

## Notes

- With a flag every place that writes a setting must set it; one that forgets it leaves old factors in use. B has no such risk.
- A setting that is not a number never compares as equal: B works it out each time.
- In B, D and E the kept settings must begin with a value that never occurs (not a number). If they begin with 0, a first setting of 0 finds factors that were never worked out.
- If another thread writes the settings, clear the flag before you read them. If it is cleared after that, a setting written in between is lost.
- Not exactly the same result: within a small rounding error for F; the others give the same.
