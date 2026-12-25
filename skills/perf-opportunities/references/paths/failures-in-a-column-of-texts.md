# Failures in a column of texts

Problem: Turn a column of texts into numbers, where a bad text gives a missing value.

Search words: atoi, exception, nullable

## Versions

- **A**: the parser throws an exception with a message; the loop catches it for each row
- **B**: the parser returns the number or a finished message
- **C** `datafusion-049`: the parser returns the number or a function that would make the message
- **D** `duckstation-055`: the parser returns the number or a small code; the caller makes the message
- **E** `kafka-084`: the parser returns the number or "none"
- **F** `datafusion-049`: the parser returns the number or "none"; the loop sets one bit for each failure in a word for 64 rows and makes messages afterwards

## Go straight to

- use: only which rows are bad is needed: **F** (`datafusion-049`). Gain over A 0.99-293x, B 0.97-9.9x, C 0.99-1.12x, D 0.99-1.12x, E 0.97-1.11x.
- use: the message of every bad row is read: **B**. Gain over A 1.17-28x, C 0.97-1.03x, D 0.99-1.03x, E 0.97-1.09x, F 0.99-1.10x.
- Anything else: **E** (`kafka-084`), the best over all measured cases without special needs. Gain over A 1.00-265x.

## Notes

- As long as no text is bad, an exception costs nothing; from about one bad text in 1,000 it does.
- E and F have to look at a bad text a second time if its message is needed.
- The exceptions here are those of a compiled language (Rust), without a list of the calls. In other languages they cost other amounts, often more.
