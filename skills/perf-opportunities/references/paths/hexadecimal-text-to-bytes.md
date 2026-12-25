# Hexadecimal text to bytes

Problem: Turn text of hexadecimal digits into bytes, and say no if a character is no digit.

Search words: hex decode, swar, nibble

## Versions

- **A**: each character goes through a chain of range tests
- **B**: a table by the character, with a test for each digit
- **C** `curl-090`: a signed table in which a wrong character is negative; one test for the two digits of a byte
- **D** `curl-090`: the same table, one test for eight digits
- **E** `curl-090`: the same table, all marks are collected and tested once at the end
- **F** `simdutf-018`: a table by two characters, tested once at the end. Takes more memory.
- **G** `simdjson-089`: eight characters in one word are tested and converted with additions and masks
- **H** `dotnet-158`: 16 characters at a time: the reading as a digit and the reading as a letter are both made, the smaller one counts

## Go straight to

- size: 2 digits at a time: **B**. Gain over A 1.23-1.93x, C 0.99-1.19x, D 1.09-1.36x, E 1.01-1.36x, F 0.95-1.31x, G 1.18-1.51x, H 1.00-1.15x.
- size: 16 digits and more: **H** (`dotnet-158`). Gain over A 7.7-59x, B 1.69-6.6x, C 1.65-5.3x, D 1.75-5.1x, E 1.91-9.3x, F 1.60-7.8x, G 1.38-7.7x.
- Anything else: **H** (`dotnet-158`), the best over all measured cases without special needs. Gain over A 1.14-59x.

## Notes

- If the answer is no, the versions leave different bytes in the output. Use the output only after a yes.
- The number of characters must be even; test it before.
- The time depends on where a wrong character stands, and the addresses in the tables depend on the digits. Do not use A to F for keys and other secrets.
- H uses only SSE2. For texts of 16 bits it narrows them so that a character above 255 stays wrong. A rest of fewer than 16 characters is read again with the last 16; a text of fewer than 16 goes through C.
- With texts of 16 bits, B to G need a test for characters above 255 besides the table or the word.
