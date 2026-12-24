# Evidence and related prompts

Use these observations to choose probes. They cannot establish who wrote any particular code, how prevalent a problem is, or whether a specific fix is appropriate.

- [Karpathy on X](https://x.com/karpathy/status/2015883857489522876) describes elaborate abstractions and leftover code. Inspect responsibility and actual reachability before deleting anything.
- [Claude Code discussion on duplicate helpers](https://www.reddit.com/r/ClaudeCode/comments/1w6i5f4/) motivates searching for existing owners and preventing recurrence at the shared boundary.
- [Reports of silent success](https://www.reddit.com/r/ClaudeAI/comments/1sdmohb/) motivate following failures through data storage and UI, especially when demos or mocks are reachable.
- [Codex discussion of mutation probes](https://www.reddit.com/r/codex/comments/1wjqc8h/) and [Claude Code discussion of altered tests](https://www.reddit.com/r/ClaudeCode/comments/1ynscpo/) motivate checking whether a plausible wrong result would still pass.
- [SWE-Bench+](https://arxiv.org/abs/2410.06992) investigates test adequacy and solution leakage. [Post-merge quality study](https://arxiv.org/abs/2601.20109) compares findings before and after merged agent patches. These studies concern particular datasets and checks.
- [Package hallucination study](https://arxiv.org/abs/2612.29676) motivates verifying dependencies against the installed target.
- [React’s effect guidance](https://react.dev/learn/escape-hatches) explains derived data and synchronization lifetimes. Apply the ownership questions across stacks while respecting the target runtime.

## Related prompts

In the [optimization library](https://prompts.kravening.net/), start with [06 — shared defects](https://prompts.kravening.net/#p06), [08 — similar code](https://prompts.kravening.net/#p08) and [11 — test quality](https://prompts.kravening.net/#p11). Use 01–02 for coverage and second review, 04 for isolation, 07 for merges, 10 for runtime-specific simplification and 22 for eliminating redundant work. Prompt 54 concerns generated files on disk. Keep that separate from removing unreachable source.
