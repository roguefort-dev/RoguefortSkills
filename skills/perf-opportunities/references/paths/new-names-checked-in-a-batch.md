# New names checked in a batch

Problem: Check thousands of new paths against a set of paths in which no path may be a folder of another one, and add those that fit.

Search words: trie, git index

## Versions

- **A**: a hash table of all paths and all their folders; the new paths are asked and added one by one
- **B** `dolphin-211`: a tree with one level for each part of a path; the new paths are followed and added one by one
- **C** `sqlite-171`: the new paths are sorted and then joined with the sorted list of the old ones, which gives a new list

## Go straight to

- size: 10,000 paths or more, 5,000 new ones: **A**. Gain over B 1.32-1.47x, C 3.1-5.6x.

## Notes

- See the path `new-name-among-nested-names` if the new paths come one at a time.
- If two new paths exclude each other, the first one in the order of the input must win in every version.
- The times of A and B include taking the new paths out again, C makes its new list each time and leaves the old one as it is.
- A and B were measured with a cheap hash. If strangers choose the names, take a hash that resists chosen keys; it costs more.
