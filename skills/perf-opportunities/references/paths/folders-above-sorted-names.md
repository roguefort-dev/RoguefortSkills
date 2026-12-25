# Folders above sorted names

Problem: For each of many names test whether every folder above it is a real folder.

Search words: symlink, stat, lstat, prefix cache

## Versions

- **A**: a question to the file system for every folder of every name
- **B** `dolphin-023`: all answers are kept in a table, the bad ones too; each name goes through its folders from the top. Not if folders can change while the names are worked through.
- **C** `dolphin-023` + `nginx-020`: the same table, but a name is cut from its end, and the first known folder ends the search. Not if folders can change while the names are worked through.
- **D** `ppsspp-214`: only the folder of the name before is remembered. Not if folders can change while the names are worked through.
- **E** `pebble-013`: the deepest folder found good is remembered, and the last bad one; only what differs from it is asked. Not if folders can change while the names are worked through.
- **F** `ppsspp-175`: a folder is listed once, and the kinds of all entries in it are kept in a table. Not if folders can change while the names are worked through.
- **G** `pebble-013`: the names are sorted first, then as E. Not if folders can change while the names are worked through.

## Go straight to

- order: names sorted (fewest a name): **F** (`ppsspp-175`). Gain over A 165-253x, B 2.4-2.6x, C 2.4-2.6x, D 14-21x, E 2.4-2.6x, G 2.4-2.6x.
  - If folders can change while the names are worked through: **A**.
- order: names in any order (fewest a name): **F** (`ppsspp-175`). Gain over A 165-253x, B 2.4-2.6x, C 2.4-2.6x, D 165-253x, E 154-227x, G 2.4-2.6x.
  - If folders can change while the names are worked through: **A**.

## Notes

- Counted questions and listings. A listing of a folder with very many entries costs more than one question.
- Among the versions that ask equally often, E has the least work of its own for sorted names and C for names in any order.
- F needs the right to list each folder, and a file system that tells upper and lower case apart, or a comparison of names that follows its rule.
