# Choosing technique families for the scanner pilot

A library of performance-technique cards is being turned into an offline scanner that shortlists code locations where a specific change still applies. The pilot covers a small set of technique *families*. A family groups cards that a reviewer would treat as the same finding: the same evidence in the code, the same preconditions, and the same recommended change.

## Input

`<repo root>\.cache\work\pilot\family-candidates.md` — candidate cards with their principle, "applies elsewhere" and "watch out" text, how many labelled changes (commits that applied the technique, with before and after code) exist for them in the mined corpus (curl, liquid-dsp, Opus, VOLK, CMSIS-DSP), and their nearest cards in the whole 5,521-card library.

Fetch any other card with: `grep -A 6 "^### <id> " <repo root>\skills\perf-opportunities\references\cards\<prefix>.md` (the prefix is the id without the number).

## Choose 12 to 16 families

Every family must satisfy all of these:

1. **Locally observable.** The slow shape and the fact that the change applies can be seen in one function or a window of about 60 lines. Families that need callers, configuration, workload data or a whole-program view are out.
2. **One recommended change.** If two cards share evidence but recommend different changes, they are different families (knowing a hash table's final size supports pre-sizing it, not changing its probe sequence).
3. **Enough evidence.** Together, its member cards have labelled changes in at least 5 distinct commits in the corpus. Prefer families seen in two or more corpus projects.
4. **Portable.** The technique makes sense in ordinary Rust and TypeScript application or DSP code, not only in C with intrinsics. Exclude families whose only form is hand-written SIMD intrinsics, assembly, compiler flags or build configuration, OS-specific system calls, or network-protocol machinery.

Mix the set: about half with a crisp syntactic before-shape that a syntax-tree rule could match (a per-element copy loop, an allocation inside a loop, a division by a loop-invariant value), and about half that need semantic judgment (a value recomputed per call that depends only on fixed parameters, a buffer rebuilt per call that could be reused).

For each family, audit the nearest cards listed under its members: add a neighbour as a sibling member when it would produce the same finding, and record it under `not_this` with the precondition or change that differs when it would not.

## Output

Write `<repo root>\.cache\work\pilot\families.json` with the Write tool: a JSON array, one object per family:

```json
{
  "id": "short-kebab-id",
  "name": "imperative name of the change, 4-10 words",
  "cards": ["card ids that are core members, with labelled changes"],
  "siblings": ["card ids from anywhere in the library that describe the same finding"],
  "evidence": "what the BEFORE code looks like, language-neutral, 1-2 sentences",
  "preconditions": ["each condition that must hold for the change to be correct and worthwhile"],
  "change": "the recommended change, 1 sentence",
  "already_applied": "what code that already has the technique looks like, 1 sentence",
  "not_this": [{"card": "id", "reason": "which precondition or change differs"}],
  "shape": "syntactic or semantic",
  "rust": "how the before-shape typically appears in Rust, 1 sentence",
  "typescript": "how it typically appears in TypeScript, 1 sentence, or null if it does not apply"
}
```

Reply with only the family ids and, for each, the number of labelled commits across its core cards as the candidates file reports them.
