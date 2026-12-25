# Modules entered in a global table

Problem: Many short instances of modules start and end in several threads; a global table tells to which module an address belongs.

Search words: address space, rwlock, wasm, registry

## Versions

- **A**: each instance enters its module and takes it out again, both under the write lock
- **B**: the entry has a counter that is changed under the read lock; the write lock is taken only for the first and the last use
- **C** `rocksdb-161`: 16 tables with a lock each, chosen by the address. Not if one module can lie in the areas of two tables.
- **D** `envoy-110`: the module is entered once when it is made; an instance only holds a counted reference to it

## Go straight to

- size: any: **D** (`envoy-110`). Gain over A 1.00-61x, B 1.01-101x, C 1.02-11x.

## Notes

- The module must leave the table before its code is released, and nobody may still ask for its addresses then.
- Not exactly the same result: within how long a module stays in the table: in the last version it stays while no instance of it runs.
