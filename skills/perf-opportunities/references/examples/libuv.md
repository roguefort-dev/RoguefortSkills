# Before/after examples for libuv cards (1 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libuv-NNN /{p=1;print;next} /^## /{p=0} p' libuv.md

## libuv-064 — Create helper threads lazily, with explicit stacks reserved rather than committed

### Generic form
Before:
```text
worker = create_thread(run)      // size chosen by the OS
```
After:
```text
attributes.stack_size = 1 MiB    // measured maximum + margin
worker = create_thread(run, attributes)
```
