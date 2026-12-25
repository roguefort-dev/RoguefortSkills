# Error text made before the check

Problem: Look up a name and report an error with a helpful text if it is missing.

Search words: error message, exception, cold path, stack trace

## Versions

- **A**: the text of the error is made before the lookup
- **B** `datafusion-049`: the text is made in the branch of the failure
- **C** `kafka-084`: the error holds the parts of the text, and the text is made when it is printed. Not if the error must live longer than the name and the list that its text is made from.
- **D** `datafusion-049`: a miss is a normal result without any error. Not if the caller needs the reason of the failure.

## Go straight to

- hits: the name is always there: **B** (`datafusion-049`). Gain over A 10-44x, C 0.95-1.01x, D 0.91-0.97x.
- hits: half of the names are missing: **D** (`datafusion-049`). Gain over A 16-52x, B 8.8-27x, C 1.01-1.11x.
  - If the caller needs the reason of the failure: **C** (`kafka-084`). Gain over A 15-51x, B 8.1-26x.
    - If the error must live longer than the name and the list that its text is made from: **B** (`datafusion-049`). Gain over A 1.82-1.98x.
- Anything else: **B** (`datafusion-049`), the best over all measured cases without special needs. Gain over A 1.82-44x.

## Notes

- See the path `failures-in-a-column-of-texts` if a whole column of texts is turned into numbers and some are bad.
- In C the list must not change before the text is made.
- Not exactly the same result: within the error: C makes the text only when it is printed, and D only says that nothing was found.
