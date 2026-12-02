# Writing generic "before" code for technique cards

A technique library holds cards that each describe one performance optimization. A search tool matches real source code against the cards to find places where a technique could apply. Card prose describes the fix; real code that needs the fix looks nothing like that prose. Your job is to write, for each card, what code looks like BEFORE the technique is applied: the slow shape a reviewer would spot.

## Input

The batch file named in your task. One card per line, tab-separated: card id, title, principle, why it is faster.

## Output

Write one file, named in your task, with the Write tool. One record per card, in the order of the batch file, in exactly this format:

```
===== <card id>
signal: <one sentence>
--- c
<C code>
--- ts
<TypeScript code>
```

### signal

One sentence describing the shape of the code that has NOT yet had the technique applied, in language-neutral terms, as something a reviewer could recognise in any codebase. Describe what is there, not the fix. Good: "a loop that calls a trigonometric function per sample with an argument that advances by a constant step". Bad: "should precompute the table" or "the code is slow".

### code

Two short snippets, 6 to 20 lines each, that show the same slow shape, one in C and one in TypeScript. They are the BEFORE code: the technique is absent and would apply.

- Write realistic code as it would appear in an ordinary project: plausible function and variable names from some concrete domain (pick a different domain for the TypeScript version than for the C version: audio, networking, parsing, UI, database, game loop, file handling, and so on). Do not name things after the technique and do not add comments that point at the problem.
- Keep the real standard-library calls that are part of the pattern (`malloc`, `memcpy`, `strlen`, `sin`, `Array.prototype.push`, `JSON.parse`, `Math.sin`, `new Float32Array`).
- The TypeScript version is the same pattern as it would naturally appear in TypeScript, not a line-by-line translation. If the technique has no sensible TypeScript form (hand-written SIMD intrinsics, compiler flags, cache-line alignment, assembly), write `none` on the line after `--- ts`.
- If the technique is not visible in code at all (a build setting, a benchmarking practice, a deployment choice), write `none` under both `--- c` and `--- ts`, and still write the signal as a description of the situation.
- No markdown code fences, no blank records, no commentary between records.

Work through every card in the batch. Reply with only: how many records you wrote and how many had no code.
