# Upgrade paths: format and rules

One page for each problem. You write the problem, the versions and the cases; the script works out every target, number and link. Never write a target or a gain by hand.

```
== slug-of-the-problem
M name-of-the-program            only if it differs from the slug
P One sentence: what the code has to do.
K popcount, set bits              usual names of the subject that the P line lacks (optional)
S same                           every version gives the same result; or: S within <tolerance in words>
A reuse | if each query is new    a condition of your own (see below; a page can have several A lines, one for each), with the words for the case that it does not hold
0 the plain original
1 `redis-042` what this version looks like in code
3 {avx2} `redis-042` `simdjson-067` ...
> size: up to 64,000 keys; hits: most absent | regular expression for the names of the measured cases | note, if one is needed
> size: millions of keys | pattern | @bytes          a case about another unit than time ("ns per step", "us a chain" count as time)
U pattern | why these measured cases are not a case for a reader
X other-slug | when to use that page instead
N A condition for a correct result, or another short note.
```

- The number of a version is its number in the measurements (`paths.mjs show <program>`). Leave a number out if that variant is not a version (a test aid, or a variant of another problem).
- Conditions in braces say what a version needs: `avx2` `avx512` `bmi2` `threads` `layout` (storage order can be chosen) `memory` (clearly more memory that stays in use, about 1.5x or above, or room for several copies of the input; one copy of the input for a short time is a note, not a condition) `varies-time` (time depends on the input, not for secrets) `approximate` `unsafe` (can go wrong for some inputs), or one declared with `A`. Put several into one pair of braces, the one that readers most often cannot meet first: `{avx512 threads}`. When a target has one, the script adds the target for readers who cannot meet it.

## Rules (the script stops on each)

1. **Same problem, same result.** Two versions stand on one page only if they give the same output for the same input, or `S within` says how far they may differ. Variants of a program that do another job get a page of their own (`== new-slug` with `M program`), joined by `X`.
2. **Cards link to a page, never to a card**, once a page holds both.
3. **Cases use the fixed words** `size`, `shape`, `order`, `hits`, `rate`, `threads`, `use`, each followed by a value a reader can check in code or data. Every measured time belongs to exactly one case: no overlap, no hole (`U` for the ones left out on purpose).
4. **Targets are calculated**: the smallest mean time over the measured cases; among versions within 10% (1% for rates and memory) the one with the fewest conditions, then the fewest techniques, then the fastest. A version without an id counts as one technique, the first version as none. If the two builds disagree, each gets its target. The build with all instructions uses AVX-512 everywhere, so the advice for machines without it comes from the plain build alone.
5. **No duplicate problems**: pages that share three techniques or more, or most of them, name each other with `X`. So do pages that look alike by their words: they share two search words or more, and the shared words of `K`, name and problem line together are rare enough (the fewer pages have a word, the more it counts). If two such pages have nothing in common, a search word misleads: change it.
6. **Nothing disappears silently**: an id that leaves the library has a line in `moved.txt`.

## How to write

- A sign describes what a reader sees in the code (a loop, a table, a test), not why it is fast and not the name of the project.
- A page with a single case says `size: any`.
- Search words (`K`): at most 5 and 60 characters, in small letters, the names a programmer would type into a search. Only names of the subject or technique of this page, not of a neighbour; when in doubt leave the word out. No word that stands in the P line or the name of the page, none twice, and none on more than 25 pages, because it would find too much; the script tests this. They end the line of the page in the lists.
- Two pages that fit the same code name each other with `X`, and each condition leaves one of them out. If no condition does because the measurements disagree, both need one joint program.
- As few cases as the timings need: join measured cases in which the same version wins; split where the winner changes (`show` prints the best versions for each case).
- Simple English, short sentences. No figures: the script adds them.
