# Descriptions compared again and again

Problem: Count or find where a large description (a list of entries) differs from the one before, many times over the same items.

Search words: content hash, intern, fingerprint, descriptor

## Versions

- **A**: both descriptions are compared in full
- **B** `meshopt-007`: a hash is kept with each description; equal hashes are followed by a full comparison
- **C** `luajit-022`: equal descriptions are stored once in a table, and their addresses are compared

## Go straight to

- order: any: **C** (`luajit-022`). Gain over A 61-325x, B 4.5-252x.

## Notes

- See the path `states-found-by-many-settings` if a state is looked up in a hash map by a key of several settings.
- See the path `equal-records-stored-once` if the aim is to store less.
- Putting a new description into the table takes longer than hashing it alone: it pays only if descriptions are compared more often than they are made.
