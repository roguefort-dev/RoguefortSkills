# Parentheses or parameters

Problem: A parser meets an open parenthesis and must find out whether the parameters of a function or an expression in parentheses follows.

Search words: backtracking, lookahead, arrow function

## Versions

- **A**: it tries to read parameters; if that fails it starts again and reads an expression. Not if the text may come from strangers.
- **B** `re2-010`: the same, but places where the parameters failed are kept in a hash set and not tried again
- **C** `re2-010`: the same with one bit for each position of the text
- **D** `tantivy-021`: the common beginning of both is read once, and the next token decides
- **E**: the closing parenthesis is searched first, and the token behind it decides

## Go straight to

- shape: most parentheses are plain expressions: **D** (`tantivy-021`). Gain over A 1.10-1.26x, B 1.24-1.53x, C 1.13-1.30x, E 1.10-1.76x.
- shape: most parentheses are the parameters of functions: **D** (`tantivy-021`). Gain over A 1.00-1.03x, B 1.09-1.12x, C 1.02-1.05x, E 1.08-1.44x.
- shape: parentheses nested behind an equals sign, as in (a=(b=(c: **D** (`tantivy-021`). Gain over A 5.6-6520x, B 4.4-11x, C 3.1-8.8x, E 1.18-2.8x.
- Anything else: **D** (`tantivy-021`), the best over all measured cases without special needs. Gain over A 1.00-6520x.

## Notes

- The start doubles its time with each level of (a=(b=(c. A short hostile text can stop it for good, so do not keep it for texts from strangers, whatever the usual text looks like.
- Limit the depth as well: the calls use the stack.
- The search for the closing parenthesis must step over texts and comments that hold parentheses. The small grammar of the measurement has none.
