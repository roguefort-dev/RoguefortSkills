# Parameter by name

Problem: Read a parameter by its name from a request whose address matched a pattern such as /users/:id/posts/:post.

Search words: router, path parameters, linear search, small vector

## Versions

- **A**: the pattern is walked again until the name comes; the count gives the place of the value
- **B**: a hash map from the name to the place, with the hash of the library
- **C**: a hash map from the name to the place, with a short cheap hash
- **D** `nats-078`: the names of each pattern are cut out once and kept as a list, which is searched from the front
- **E** `envoy-004`: the place of the name is looked up when the handler is registered; the request reads by place. Not if the name is known only when the request is read.

## Go straight to

- hits: all parameters of the request are read: **E** (`envoy-004`). Gain over A 13-70x, B 16-23x, C 11-15x, D 8.2-14x.
  - If the name is known only when the request is read: **D** (`nats-078`). Gain over A 1.56-5.2x, B 1.69-1.99x, C 1.08-1.40x.
- hits: one of several parameters is read: **E** (`envoy-004`). Gain over A 30-58x, B 18-20x, C 13-14x, D 14-20x.
  - If the name is known only when the request is read: **C**. Gain over A 2.4-4.2x, B 1.38-1.45x, D 1.11-1.46x.
- Anything else: **D** (`nats-078`), the best over all measured cases without special needs. Gain over A 1.56-5.2x.

## Notes

- See the path `one-known-path-against-patterns` for finding the pattern.
- A cheap hash is safe here because the names come from the patterns of the program and not from the request.
- Each name may stand only once in a pattern: if it stands twice, the maps give the last place and the others the first. Decide also what a missing name gives.
