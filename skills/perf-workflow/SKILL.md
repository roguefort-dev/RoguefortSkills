---
name: perf-workflow
description: Run a complete optimization sweep with parallel reviews, perf-opportunities, perf-aio, measured implementation and regression checks. Invoke /perf-workflow alone for the current project or specify a narrower scope or audit-only mode.
---

# Performance workflow

A bare invocation means review the entire current project, implement verified improvements locally and report results. Start without a questionnaire. Respect narrower requests, audit-only mode and repository rules. A worker assigned one unit never starts another full sweep.

## Coordinate the review

1. Locate the project root and applicable instructions. Record revision, existing edits, target environments and real user journeys. Preserve unrelated work. Derive budgets from application requirements and measured behavior. Don’t lower fidelity, resolution, refresh rate, accuracy, correctness or coverage to meet a target.
2. Resolve **perf-opportunities** and **perf-aio** by skill name or sibling directory. Read both SKILL.md files. Follow perf-opportunities for inventory, full-file review, lens indexes, card verification and the report. Follow perf-aio’s router for each bottleneck, starting with benchmarking.md. Use its cross-domain transfer method when a different subsystem solves the same cost problem. If a dependency is missing, check the installed skill roots and RoguefortSkills checkout, record the gap and continue all independent work. Never claim missing coverage.
3. Build a resumable checklist keyed by revision, unit, file and category. Include tests, configs, schemas, shaders, workers and build scripts. Record generated, vendored and output exclusions. Read [Review](review.md) and [Build and tests](build.md) every run. Evaluate every remaining row and record scope or a concrete reason for skipping. Apply multiple rows to the same unit where needed.

| Master prompt | Apply when |
|---|---|
| [Rendering](rendering.md) | Frames, drawing, shaders, GPU passes or visual assets |
| [Interaction](interaction.md) | Interactive controls, animation, editors or input |
| [Audio and DSP](audio.md) | Audio processing, synthesis, streaming or callbacks |
| [Loading and data](data.md) | Startup, persistence, databases, network, sync or assets |
| [Hosting and search](hosting.md) | Hosting for deployed services. SEO only for public, indexable web pages |
| [Storage and devices](devices.md) | Saved files, caches, captures, hardware or platform integration |

4. Spawn subagents up to available capacity in waves, assigning disjoint units. Supply root, exact files, relevant master prompts, both skill paths, reference indexes, contract and baseline. Ask for every verified match including cold paths, supporting code locations, callers, technique IDs, evidence, uncertainty, candidate alternatives and exact coverage. Review a unit yourself while workers run. Reassign incomplete units. If delegation is unavailable execute the same passes sequentially. One coordinator owns the report and benchmark hardware. Serialize measurements, parallelize unrelated inspection. Give a fresh reviewer a separate pass over assumptions, omissions and cross-unit behavior.
5. Produce performance-opportunities.html using the companion template before changes. Reconcile results against the manifest. Group duplicated causes while retaining distinct affected paths and small gains. Keep project-specific hypotheses separate from verified catalogue matches. In audit-only mode stop here.

## Implement and verify

- Work highest impact first through the entire checklist. Assign independent edits with explicit file ownership. Coordinate shared changes centrally. Before each change capture a representative release baseline and output oracle. Test the smallest affected behavior first. Use matched inputs, warmup, alternating paired runs, median and tail latency, memory, throughput and relevant quality counters. Measure cold and warm paths separately.
- Isolate one hypothesis at a time. If results are noisy repeat without contention. Trace a regression to the responsible stage or intermediate revision, check the implementation and try a different algorithm, layout or schedule. Compare replacements with the original. Keep reproducible gains of any size that pass correctness and all affected workload budgets. Withdraw only your unsuccessful changes. If evidence is insufficient, leave the original in place and record the precise missing check.
- Recheck combined changes against the starting revision on representative end-to-end workloads and supported fallbacks. For concurrent merges compare with both parent implementations. Revisit every skipped item. Stop when every file, applicable prompt and finding has a recorded disposition or a concrete blocker. Resume from that checklist after interruption, refreshing changed units.
- Update the report with a status per finding, reproduction commands and ranked gains showing before, after, units, workload and speedup (old/new for duration, new/old for throughput). Separate microbenchmarks, application results, resource savings and experiments. Never sum overlapping gains. Summarize coverage, retained wins, checks and unresolved limitations. Keep raw captures local. Follow project commit rules. This invocation alone does not authorize publishing, paid operations, deleting user data or changing system settings.
