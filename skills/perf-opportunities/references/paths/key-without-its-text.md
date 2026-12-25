# Key without its text

Problem: A generator makes a text and the key of that text, and most callers need only the key.

Search words: cache key, macro

## Versions

- **A**: the text is always made, also if only the key is asked
- **B** `dolphin-107`: a switch of the generator leaves out all work that serves only the text

## Go straight to

- use: only the key is wanted: **B** (`dolphin-107`). Gain over A 64-70x.
