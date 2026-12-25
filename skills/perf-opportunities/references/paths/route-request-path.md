# Route request path

Problem: Find the handler for a path in a list of patterns with fixed parts and named parts such as /user/:id.

Search words: trie, radix tree, regex, path parameters

## Versions

- **A**: pattern and path are split at the slashes again for every pattern
- **B** `nats-078`: the patterns are split when they are added, the path once for each request; then every pattern is tested
- **C**: a tree with one level for each part; the children of a node are compared one after the other
- **D**: the same tree, but the next part is cut from the path only when the search needs it
- **E** `nginx-010`: the same levels, with a hash table for the fixed children of a node
- **F** `envoy-013`: a tree of characters in one array; chains without a fork are joined to one text, and ":" takes everything up to the next slash

## Go straight to

- size: any: **F** (`envoy-013`). Gain over A 3.1-179x, B 1.50-12x, C 1.38-2.8x, D 1.19-2.5x, E 1.04-2.1x.

## Notes

- The trees return the pattern with the fixed part before the one with a name, at every level. A and B return the first one of the list. Both are the same only if the list is sorted that way.
- A named part matches an empty text at the end of a path in A to E, but not in F.
- B to E as measured take paths of at most 16 parts; longer ones are not found.
- The hash table used a quick hash without a key. The names in it come from the program, so strangers cannot fill it.
- Only the handler was looked up. The texts of the named parts were not handed out.
- Not exactly the same result: within the limits in the notes: the order of the patterns, empty parts, and paths of more than 16 parts.
