# Double with very many digits

Problem: Print a 64-bit float exactly, with as many decimals as the user asks for, up to thousands.

Search words: printf, dtoa, tofixed, bignum, arbitrary precision

## Versions

- **A**: the fraction, a number of many words, is multiplied by 10^9 for every nine digits that are asked for
- **B** `fmt-005`: the same steps, but only up to the last decimal that can differ from zero, which follows from the exponent; the rest is filled with zeros
- **C** `dotnet-008`: the same steps; words at the low end that have become zero are left out, and the work ends when none is left
- **D**: the formatting function of the library

## Go straight to

- size: up to about 17 decimals: **A**. Gain over B 0.98-1.05x, C 0.97-1.14x, D 1.85-8.8x.
- size: 100 decimals or more; use: numbers of ordinary size: **C** (`dotnet-008`). Gain over A 1.62-59x, B 1.01-1.06x, D 7.1-13x.
- size: about 100 decimals; use: numbers as small as 1e-300: **D**. Gain over A 1.69-1.90x, B 1.68-1.81x, C 2.0-2.1x.
- size: 1,000 decimals or more; use: numbers as small as 1e-300: **C** (`dotnet-008`). Gain over A 1.18-6.2x, B 1.18-1.24x, D 13-14x.
- Anything else: **C** (`dotnet-008`), the best over all measured cases without special needs. Gain over A 0.84-59x. Slower than A in "numbers near 1e-300, 100 decimals" (compiled for plain x86-64).

## Notes

- See the path `text-of-a-number-with-few-decimals` if at most 6 decimals are wanted.
- See the path `shortest-text-of-a-double` if the text only has to give the same number back.
- For numbers of ordinary size B and C are equal within a few percent.
- Numbers near 1e-300 have only zeros among their first 100 decimals. A test of the exponent could write these at once; that was not measured.
- All versions round halves to even: A to C look at the words that are left of the fraction after the last digit.
- D is the function of the standard library of Rust; those of other languages can behave differently.
- A to C as measured take numbers from 0 to below 2^63. Write the sign first, treat infinity and NaN apart, and use another way for the part in front of the point of larger numbers.
