# Scopes where a name is live

Problem: For each variable, find the scopes between its declaration and its uses, in a tree of scopes.

Search words: dominator, lca, ancestor, closure

## Versions

- **A**: each variable owns a set of bits from the start; every use marks all scopes on the way up to the declaration
- **B** `box2d-023`: the same, but the walk up ends at the first scope that is marked already
- **C** `haproxy-064`: a variable gets its set at its first use in another scope; every use walks the whole way
- **D** `box2d-023` + `haproxy-064`: the set is made at the first use in another scope, and the walk ends at the first marked scope
- **E**: one number for each scope says which variable marked it last; a scope that is new for the variable is appended to a list. Not if later code must ask quickly whether one given scope is among them.

## Go straight to

- size: about 50 to 2,000 scopes; use: 1 or 2 uses for each variable: **D** (`box2d-023` + `haproxy-064`). Gain over A 1.27-1.55x, B 0.99-1.40x, C 1.11-1.65x, E 1.13-3.0x.
- size: about 50 to 2,000 scopes; use: up to 30 uses for each variable: **B** (`box2d-023`). Gain over A 2.1-5.7x, C 2.4-6.7x, D 1.02-1.16x, E 0.95-2.5x.
- size: about 20,000 scopes: **E**. Gain over A 1.24-5.2x, B 0.88-2.5x, C 1.20-6.1x, D 0.82-1.83x. Slower than B in "20000 scopes, deep, up to 30 uses" (compiled with AVX-512), D in "20000 scopes, deep, up to 30 uses" (compiled with AVX-512).
  - If later code must ask quickly whether one given scope is among them: **D** (`box2d-023` + `haproxy-064`). Gain over A 1.38-5.7x, B 1.06-1.39x, C 1.08-6.4x.
- use: memory counts; size: 2,000 scopes or more; shape: a flat tree (fewest bytes): **E**. Gain over C 8.5-20x.
  - If later code must ask quickly whether one given scope is among them: **C** (`haproxy-064`).
- use: memory counts; size: 2,000 scopes; shape: a deep tree (fewest bytes): **C** (`haproxy-064`). Gain over E 1.31-1.37x.
- use: memory counts; size: 20,000 scopes; shape: a deep tree (fewest bytes): **E**. Gain over C 4.8-5.1x.
  - If later code must ask quickly whether one given scope is among them: **C** (`haproxy-064`).
- Anything else: **D** (`box2d-023` + `haproxy-064`), the best over all measured cases without special needs. Gain over A 1.27-5.7x.

## Notes

- The walk may end at a marked scope only if every mark was made by a walk up to the same declaration. Then all scopes above it are marked too.
- In the measured programs 6 of 10 variables are used only in their own scope. Without such variables a set made at the first use saves nothing.
- The sets lie in memory that is kept from call to call and cleared when a variable takes one.
- Every use must lie in the scope of the declaration or below it. Otherwise the walk up never meets its end.
- D takes the same memory as C.
- Not exactly the same result: within the form of the result: E gives a list of scopes for each variable, the others give a set of bits.
