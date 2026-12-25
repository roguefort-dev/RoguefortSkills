# Context for each request

Problem: Have a context with several parts of its own (buffers, a list, a hash table) ready for each request.

Search words: pool, arena, reuse, allocation

## Versions

- **A**: the context and all its parts are made for each request
- **B** `memcached-039`: a list of ready contexts; a request takes one, and it is cleared when it is given back, but its parts keep their memory

## Go straight to

- size: any: **B** (`memcached-039`). Gain over A 2.4-2.9x.

## Notes

- See the path `object-for-each-call` if the object has no parts of its own.
- Clear every part, or one request sees the data of another. Drop a context whose buffers have grown very large.
- Measured with one thread. The list has one lock; if many threads take contexts, give each thread a list of its own.
