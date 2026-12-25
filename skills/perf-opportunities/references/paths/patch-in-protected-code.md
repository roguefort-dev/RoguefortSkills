# Patch in protected code

Problem: Change a few bytes in a large area of generated code that is kept without the right to write.

Search words: mprotect, tlb shootdown, write protect

## Versions

- **A**: the whole area is made writable, changed and protected again
- **B** `flycast-197`: only the page with these bytes is made writable and protected again

## Go straight to

- size: any: **B** (`flycast-197`). Gain over A 5.0-439x.

## Notes

- See the path `code-changes-told-to-the-system` if the question is how the system learns of the change.
- If the bytes cross the border of a page, unprotect both pages.
- Measured on Windows, with one thread. No other thread may run the page while its rights are changed.
