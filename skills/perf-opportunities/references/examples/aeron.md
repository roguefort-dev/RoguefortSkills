# Before/after examples for aeron cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## aeron-NNN /{p=1;print;next} /^## /{p=0} p' aeron.md

## aeron-070 — Replace loops and maths with a small precomputed table indexed by a bit intrinsic

### Generic form
Before:
```text
digits = 1
while v >= 10:
    v = v / 10; digits += 1
```
After:
```text
pow10 = [0, 10, 100, 1000, ...]
bits = WORD_BITS - leading_zeros(v | 1)
guess = (bits * 1233) >> 12          // bits * log10(2)
digits = guess + 1
if v < pow10[guess]: digits -= 1
```
