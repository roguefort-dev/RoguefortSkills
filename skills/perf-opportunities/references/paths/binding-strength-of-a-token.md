# Binding strength of a token

Problem: Say in the loop of an expression parser whether the next token is an operator that binds more tightly than a given strength.

Search words: precedence, pratt

## Versions

- **A**: the kind is compared with one operator after the other, and each hit returns its strength
- **B**: one match or switch over the operators, left to the compiler
- **C** `oxc-035`: a table with a strength for each of the 256 kinds; everything that is no operator has strength 0, so one comparison is enough
- **D** `sqlite-102`: the operators have numbers in a row: a range test, then a short table for the operators alone. Not if the numbers of the kinds are given and cannot be chosen.

## Go straight to

- size: any: **C** (`oxc-035`). Gain over A 1.44-2.9x, B 2.7-3.6x, D 1.30-1.34x.

## Notes

- See the path `group-of-a-token-kind` if only yes or no is wanted for a group of kinds.
- In C the weakest operator must have a strength above 0.
