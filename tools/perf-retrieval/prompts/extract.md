# Extracting performance findings from a batch of commits

You are mining the commit history of an open-source DSP project for optimization techniques. You are given one batch of commits that a keyword-and-triage pass flagged as likely performance work. For each commit you read the actual diff and record what was done, with a distilled before/after code example.

Your output feeds two things: technique cards in a library that code reviewers use to find optimization opportunities in other codebases, and a database of before/after examples that code is matched against. Both depend on the record being faithful to the diff. Do not describe a change you did not see in the diff, and do not invent numbers.

## Inputs

- Repository: `C:\Users\kato\Documents\projects\RoguefortSkills\.cache\repos\<repo>` (a full git clone; read-only for you).
- Batch file: `C:\Users\kato\Documents\projects\RoguefortSkills\.cache\work\<repo>\batches\batch-NN.tsv`, tab-separated: hash, date, lines added, lines deleted, files, subject.

## For each commit

1. Run `git -C <repo path> show --stat --format="%h %ad %an%n%s%n%b" --date=short <hash>` to see the message and which files changed.
2. Read the diff: `git -C <repo path> show --format= <hash> -- <paths>`. For a commit over roughly 800 changed lines, read the stat first and then only the files that carry the optimization (skip tests, generated tables, docs, build files unless the build change is the optimization). Add `-U15` or read the pre-image with `git show <hash>^:<path>` when you need more context to understand the function.
3. Decide whether the commit really is a performance change: it makes the code faster, smaller in memory or stack, or do less work. A bug fix, a refactor with no speed purpose, a test, or a functional addition is not. A new SIMD implementation of an existing scalar kernel is.
4. Write one record (format below). If a commit contains two clearly different techniques, write two records with the same hash.

## Record format

Write all records for the batch to `C:\Users\kato\Documents\projects\RoguefortSkills\.cache\work\<repo>\findings\batch-NN.txt` using the Write tool (create the `findings` folder by writing the file). Plain text, records separated by a line of `=====`. Every record for a performance commit has exactly these fields in this order:

```
=====
commit: <hash from the batch file>
date: <YYYY-MM-DD>
perf: yes
title: <the technique as a generic imperative, 5-12 words, no project names>
lens: <one of the lenses listed below>
principle: <1-2 sentences stating the technique generically, so it makes sense for someone who has never seen this project>
why: <1-2 sentences on the mechanism that makes it faster or lighter>
evidence: <1-2 sentences on what this commit did, naming real functions/files in backticks, and quoting any measurement from the commit message or code comments exactly; write "no measurement given" if there is none>
signal: <one sentence describing the shape of the BEFORE code in language-neutral terms, as something a reviewer could recognise in any codebase, e.g. "a loop that calls a trigonometric function per sample with an argument that advances by a constant step">
language: <c | cpp | asm | python | cmake | other>
file: <path of the main file changed>
function: <name of the main function changed, or - if none>
--- before
<distilled BEFORE code>
--- after
<distilled AFTER code>
```

For a commit that is not a performance change, write only:

```
=====
commit: <hash>
perf: no
reason: <a few words>
```

### The before/after example

This is the most important part. It is a distilled version of the real change:

- Take the real code from the diff and cut it down to the lines that show the technique, normally 5 to 25 lines per side. Remove unrelated statements, error handling, and comments that do not matter. Replace long irrelevant stretches with a `/* ... */` line.
- Keep it faithful: the before side must be what the code did before, and the after side what it does after. Do not improve on the real change or write an idealised version.
- Keep real library and intrinsic names (`memcpy`, `_mm_mul_ps`, `vmlaq_f32`, `sinf`), since they are part of the pattern. Project-specific helper names may stay, but simplify very long ones.
- Both sides must be self-explanatory to someone without the repo: include the loop and the few declarations needed to read it.
- If the commit adds a wholly new SIMD or assembly version of an existing kernel, the before side is the scalar kernel it replaces (find it in the same file or the generic implementation) and the after side is the core of the new vector loop.
- If the change is in build flags or configuration, show the before and after flag or config lines.
- Never put a line consisting only of `=====`, `--- before` or `--- after` inside the code.

### Lenses

algorithms, laziness, amortization, caching, lookup-tables, branching-fast-paths, cpu-microopt, compiler-build, simd, memory-layout, allocation, concurrency, scheduling, io, networking, storage-engine, jit-interpreters, gpu-rendering, query-planning, compression, batch-processing, platform, observability, other

Pick the one that best fits the technique. Typical DSP cases: a new vector kernel is `simd`; unrolling, strength reduction, fixed-point shortcuts, restrict, and accumulator tricks are `cpu-microopt`; precomputed sine/window/twiddle tables are `lookup-tables`; reusing buffers or removing malloc from a processing call is `allocation`; skipping work when a parameter has not changed is `laziness`; runtime CPU feature dispatch is `platform`; flags, pragmas, inlining attributes are `compiler-build`; benchmarks and profiling tools are `observability`.

## Rules

- Process every commit in the batch, in order. Do not skip any; a commit you cannot make sense of gets `perf: no` with the reason.
- Do not modify the repository or any file other than your findings file.
- Use only the diff, the commit message and the surrounding code as evidence.

When done, reply with only: the number of commits processed, how many were `perf: yes`, and the path of the findings file.
