---
name: john-wick
description: Audit and clean up codebases, including AI-generated code. Find implicit state machines, duplicated rules, patchwork fixes, excess abstractions, dead paths, silent failures, contract drift, async lifetime bugs and ineffective tests. Report by default and refactor when requested.
---

# John Wick

A cleanup sweep that finds every target in the codebase and leaves none behind. Each kind of target is a **pass** with its own guide. Load only the guide(s) for the passes being run.

## Method

Every pass follows the same loop. Each step ends on its criterion:

1. **Scope** the codebase: languages, frameworks, entry points, and what to skip (vendored, generated, build output, lockfiles, migrations history). Done when the included paths are listed. Tests are evidence and are findings themselves in the verification pass. Inspect migration history for compatibility evidence.
2. **Sweep** with the pass's lexical signals across every included path. Done when each signal has been searched in each included language and every hit is recorded against its owner (class, module, component, store, record or table).
3. **Confirm** each candidate by reading the code: reconstruct what the pass asks for and apply its confirmation criteria. Done when every candidate is marked confirmed, likely, or rejected with a one-line reason.
4. **Report** findings ranked by severity using the pass's report format. Done when every confirmed and likely finding has file:line locations and nothing found in the sweep is silently dropped (rejections are summarized by reason).

Rules for every pass:

- **Find, don't fix.** A sweep reports. Change code only when the user asks; then follow the pass's hand-off section, one finding at a time, with behavior preserved.
- **Be exhaustive, not noisy.** Cover the whole included scope; for large codebases, sweep per top-level area and say which areas were covered. A finding needs evidence from the code, not a naming hunch.
- **Cite precisely.** Every claim points at `path:line`. Quote at most the few lines that prove it.
- **Match the codebase.** Suggested fixes use the language's and project's own idioms and existing libraries before introducing new ones.

## Passes

| Pass | Finds | Load |
|---|---|---|
| Implicit state machines | Lifecycles and modes encoded in loose flags, nullable fields, status strings, counters or call-order rules instead of an explicit state type with defined transitions | [implicit-state-machines.md](implicit-state-machines.md) |
| Ownership | Duplicate rules · Local patches for shared defects · Mirrored and stale data | [ownership.md](ownership.md) |
| Structure | Speculative abstractions · Boolean modes and sprawling options · Abandoned paths and incomplete migrations | [structure.md](structure.md) |
| Failure semantics | Silent success and fake data · Contract bypasses and invented APIs · Repeated validation and ambiguous defaults | [failures.md](failures.md) |
| Asynchronous ownership | Stale completions and duplicate effects · Resource lifetime gaps · Layered retries and repeated writes | [async.md](async.md) |
| Test integrity | Tests that cannot catch the defect · Weakened checks and fixture-specific fixes | [tests.md](tests.md) |

With no pass named, run all six guides. A named subpass runs its confirmation and hand-off rules with the shared method. Track a matrix of units by subpass, including no matches, exclusions and blockers. When possible, split disjoint areas among subagents and have a fresh reviewer check cross-area findings. Reconcile aliases, imports and duplicate findings centrally. Search by semantics and references alongside each example regex. Adapt vocabulary and syntax to every language. No matches from a regex alone cannot establish coverage.

## Evidence and hand-off

Rank by observed impact. High covers reachable incorrect or lost data, duplicate durable writes and false success. Medium covers reproducible divergence, lifecycle defects and undetected contract violations. Low covers demonstrated maintenance cost without observed incorrect output. Keep confidence separate. Mark unverified reachability or intent as likely and identify what would settle it. Never infer AI authorship.

For each finding record ID, owner, pass, severity, confidence, all affected path:line sites, invariant, smallest counterexample, rejected explanations, proposed change and focused verification. Use the extra transition table for implicit machines. Merge related symptoms into one finding per underlying cause with all distinct triggers. Include counts and unresolved coverage. Never claim exhaustive results for skipped areas.

When asked to implement, preserve unrelated changes. For defects reproduce every independent path before changing the lowest common owner, then pass the same regression cases afterward. For behavior-preserving refactors characterize the existing contract and compare outputs before and after. Keep cases parameterized and small. Check only affected paths. For hot paths use perf-aio to compare equivalent workloads. Repeat the affected sweep and report remaining evidence. Never remove a guard, compatibility path or test solely because it matched a pattern.

[Research and related prompts](research.md)

Changes: [docs/CHANGELOG.md](docs/CHANGELOG.md). License: [MIT](licenses/roguefortskills-MIT.txt).
