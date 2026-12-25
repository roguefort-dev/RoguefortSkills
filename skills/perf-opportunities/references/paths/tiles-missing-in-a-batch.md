# Tiles missing in a batch

Problem: Many items need a few blocks (tiles) of data each from a slow store, and only some of the tiles are in memory.

Search words: coalesce, async, streaming

## Versions

- **A**: all tiles are loaded before the batch
- **B**: an item waits for each tile that is missing
- **C** `cycles-031`: a missing tile is marked as wanted and the item gives up; after the batch all wanted tiles are loaded together and those items start again. Not if an item cannot be started again from its beginning.
- **D** `memcached-117`: a missing tile is marked as wanted and the item keeps its state; when the tiles are loaded it goes on from there. Not if the state of an item cannot be kept while others go on.
- **E** `rocksdb-132`: first the tiles of all items are listed, then they are loaded together, then the batch runs. Not if a tile has to be read before the next one is known.

## Go straight to

- hits: a few of all tiles are used; use: a tile says which tile comes next (fewest ms of waiting): **C** (`cycles-031`). Gain over A 18x, B 3.6x, D 1.00x.
  - If an item cannot be started again from its beginning: **D** (`memcached-117`). Gain over A 18x, B 3.6x.
    - If the state of an item cannot be kept while others go on: **B**. Gain over A 5.0x.
- hits: more than half of the tiles are used; use: a tile says which tile comes next (fewest ms of waiting): **C** (`cycles-031`). Gain over A 1.64-2.5x, B 3.8-3.9x, D 1.00x.
  - If an item cannot be started again from its beginning: **D** (`memcached-117`). Gain over A 1.64-2.5x, B 3.8-3.9x.
    - If the state of an item cannot be kept while others go on: **A**. Gain over B 1.54-2.4x.
- hits: a few of all tiles are used; use: the tiles of an item are known before (fewest ms of waiting): **C** (`cycles-031`). Gain over A 18x, B 3.6x, D 1.00x, E 1.00x.
  - If an item cannot be started again from its beginning: **D** (`memcached-117`). Gain over A 18x, B 3.6x, E 1.00x.
    - If the state of an item cannot be kept while others go on: **E** (`rocksdb-132`). Gain over A 18x, B 3.6x.
      - If a tile has to be read before the next one is known: **B**. Gain over A 5.0x.
- hits: more than half of the tiles are used; use: the tiles of an item are known before (fewest ms of waiting): **E** (`rocksdb-132`). Gain over A 1.66-2.6x, B 4.0x, C 1.01-1.04x, D 1.01-1.04x.
  - If a tile has to be read before the next one is known: **C** (`cycles-031`). Gain over A 1.64-2.5x, B 3.8-3.9x, D 1.00x.
    - If an item cannot be started again from its beginning: **D** (`memcached-117`). Gain over A 1.64-2.5x, B 3.8-3.9x.
      - If the state of an item cannot be kept while others go on: **A**. Gain over B 1.55-2.4x.

## Notes

- The waiting was counted with assumed times of the store. An item of C can start once more for each tile that it misses in turn, and must not leave anything behind when it gives up.
- The memory must hold all tiles that one item needs, and the tiles just loaded must stay until the items ran again: else C never ends.
