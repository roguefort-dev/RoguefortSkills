# Before/after examples for flycast cards (2 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## flycast-NNN /{p=1;print;next} /^## /{p=0} p' flycast.md

## flycast-077 — Split data-parallel image work statically across cores

### Generic form
Before:
```text
for i in 0..n: out[i] = f(in[i])
// or: one queued task per item
```
After:
```text
run on every thread t of T:
    for i in n*t/T .. n*(t+1)/T:     // no shared state while running
        out[i] = f(in[i])
join
// best when all items cost about the same
```

## flycast-078 — Tile vertical passes by column blocks

### Generic form
Before:
```text
for x in 0..width:
    for y in 1..height-1:
        out[y][x] = f(in[y-1][x], in[y][x], in[y+1][x])   // new cache line per step
```
After:
```text
for x0 in steps of BLOCK over 0..width:
    for y in 1..height-1:
        for x in x0 .. min(x0 + BLOCK, width):
            out[y][x] = f(in[y-1][x], in[y][x], in[y+1][x])
// neighbouring rows of the block stay cached
```
