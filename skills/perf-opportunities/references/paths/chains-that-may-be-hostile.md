# Chains that may be hostile

Problem: Check a chain of certificates with names, limits of the issuers, dates and signatures, when the sender can drive up the cost of the names.

Search words: quadratic, backtracking, visited set, x.509

## Versions

- **A**: names against the limits first, signatures last
- **B** `melonds-131`: the cheap test of the dates first, then names, then signatures
- **C** `boringssl-112`: signatures first, then the names
- **D** `kafka-018`: the number of comparisons is worked out first, and a chain above a fixed limit is refused; names before signatures. Not if no honest chain may be refused.
- **E** `boringssl-112` + `kafka-018`: signatures first, then names with that limit. Not if no honest chain may be refused.
- **F** `capnp-001`: each comparison counts down a budget, the check stops at zero; names before signatures. Not if no honest chain may be refused.
- **G** `boringssl-112` + `capnp-001`: signatures first, then names with the budget. Not if no honest chain may be refused.
- **H** `h2o-150`: a limit on the bytes of a chain that are read at all, names before signatures. Not if no honest chain may be refused.
- **I** `h2o-150` + `boringssl-112` + `kafka-018`: the limit on the bytes, then signatures, then names with a limit. Not if no honest chain may be refused.

## Go straight to

- use: the mean work for a chain counts; hits: all chains are honest: **A**. Gain over B 1.00x, C 1.00x, D 0.95x, E 0.95x, F 0.98x, G 0.98x, H 1.00x, I 0.95x.
- use: the mean work for a chain counts; hits: some chains are hostile: **I** (`h2o-150` + `boringssl-112` + `kafka-018`). Gain over A 1.63-1039x, B 1.63-1039x, C 1.02-1040x, D 1.04-26x, E 1.00-6.1x, F 1.61-70x, G 1.01-71x, H 1.05-26x.
  - If no honest chain may be refused: **C** (`boringssl-112`). Gain over A 1.00-187x, B 1.00-187x.
- use: the worst single chain counts: **I** (`h2o-150` + `boringssl-112` + `kafka-018`). Gain over A 38-373x, B 38-373x, C 38-373x, D 0.99-22x, E 1.00-1.85x, F 24-25x, G 24-25x, H 38x.
  - If no honest chain may be refused: **C** (`boringssl-112`). Gain over A 1.00-9.8x, B 1.00-9.8x.
- Anything else: **C** (`boringssl-112`), the best over all measured cases without special needs. Gain over A 1.00-187x.

## Notes

- Counted with a model of the costs, no time was measured.
- A limit on the bytes does not help against hostile chains that stay just below it; the order of the checks does, as long as the sender has no right signature.
- Not exactly the same result: within honest chains of unusual size: D to I refuse those above their limit, A, B and C none.
