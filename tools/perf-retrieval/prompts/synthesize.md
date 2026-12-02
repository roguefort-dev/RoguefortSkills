# Turning one project's findings into technique cards

You are given a digest of performance findings mined from one open-source project's commit history. Each finding is one commit (or one technique within a commit) with a generic title, principle, the evidence of what the commit did, and a signal sentence. Your job is to group the findings into technique cards for a library that code reviewers use to find optimization opportunities in other codebases.

## Inputs

- Digest: `C:\Users\kato\Documents\projects\RoguefortSkills\.cache\work\<repo>\digest.txt`. Blocks look like:
  `[<commit>#<n>] <date> · <lens> · <title>` followed by `principle:`, `evidence:` and `signal:` lines. The `[<commit>#<n>]` part is the finding id.
- Style reference: read the first 40 lines of `C:\Users\kato\Documents\projects\RoguefortSkills\skills\perf-opportunities\references\cards\curl.md` to see what finished cards look like (title, principle, why, applies elsewhere, watch out).

Read the whole digest before writing anything.

## What a card is

A card is one distinct, reusable technique, stated generically enough that it could apply to a codebase in another domain or language. Findings that apply the same technique belong on one card, even if they touch different functions or happened years apart. Different techniques stay on different cards even if they touch the same function.

Aim for cards at this grain: "Unroll the dot-product loop with independent accumulators", "Precompute the window once at construction instead of per block", "Pick the kernel implementation once at startup from CPU features". Too coarse would be "Use SIMD" covering every vector commit; too fine would be one card per commit when ten commits do the same thing to ten kernels. When a project has many SIMD commits, split them by what is distinctive: the kernel shape (dot product, complex multiply, min/max search, type conversion, transcendental approximation), the trick (horizontal add at the end, handling the unaligned head and tail, FMA, wider registers), not by instruction set alone.

Every finding in the digest must be assigned to exactly one card. A finding that is too weak or too project-specific to teach anything goes in the `dropped:` list at the end with a short reason. Do not drop findings just because they are small.

## Output

Write `C:\Users\kato\Documents\projects\RoguefortSkills\.cache\work\<repo>\cards-draft.txt` with the Write tool. Plain text, cards separated by a line of `=====`, each card with exactly these fields in this order, each on ONE line:

```
=====
title: <imperative, generic, 5-14 words, no project name>
lens: <one lens from the list below>
principle: <2-3 sentences stating the technique and its precondition generically>
why: <2-4 sentences on the mechanism; include measurements only if a finding's evidence quotes them>
applies: <2-3 other settings, in the form "Web / backend: ... • Native / systems: ... • Embedded: ..." (other labels: Data / databases, Games / graphics, Audio / DSP, Mobile, ML / numerics); each names concrete APIs or situations>
watchout: <1-3 sentences on when it backfires or what to check first>
findings: <comma-separated finding ids on this card, oldest first>
examples: <1 to 3 finding ids from this card whose before/after best shows the technique; prefer small, clear, scalar-C-readable changes>
```

After the last card:

```
=====
dropped: <finding id> (<reason>); <finding id> (<reason>); ...
```

Write `dropped: none` if nothing was dropped.

### Lenses

algorithms, laziness, amortization, caching, lookup-tables, branching-fast-paths, cpu-microopt, compiler-build, simd, memory-layout, allocation, concurrency, scheduling, io, networking, storage-engine, jit-interpreters, gpu-rendering, query-planning, compression, batch-processing, platform, observability, other

Choose the lens for the card as a whole; it need not match what individual findings were tagged with.

## Writing rules

- Titles and principles are generic: no project, file or function names. Project detail lives in the findings' evidence, which is attached to the card automatically.
- Do not state a measurement that is not in a finding's evidence.
- Do not use the pipe character `|` or line breaks inside a field.
- Plain, direct prose. No marketing words.

When done, reply with only: number of cards, number of findings assigned, number dropped, and the output path.
