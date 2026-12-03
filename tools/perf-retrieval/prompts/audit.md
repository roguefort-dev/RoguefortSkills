# Auditing labelled changes for the scanner pilot

An offline scanner is being trained to find code where a specific performance change still applies. Its training and test data come from real commits: the code before a commit that applied a technique, and the code after. Those labels are noisy. A commit can touch helper functions that never showed the technique, apply it only partly, rename or move code, or do something different from what the technique card says. Your job is to check each item by reading the actual code, and to mark exactly which lines show the slow shape before and the resolved shape after.

## Input

The batch file named in your task. It starts with the specifications of the technique families involved (evidence, preconditions, recommended change, what already-applied code looks like). Then come the items, each with an id, a family, a kind, and code with numbered lines.

There are two kinds of item.

**`change`** items show one function BEFORE and AFTER a commit, plus the function's diff. The commit was cited as applying a card in the family. Decide whether this function's change really is that family's change.

**`candidate`** items show one function from the same code bases that was NOT cited for this family, chosen because it looks similar. Decide whether the family's change applies to it as written.

If you need more context (the rest of the file, the commit message, a caller), the repository and commit are given; run `git -C <repo> show <commit>` or `git -C <repo> show <commit>^:<path>`. Do not modify any repository.

## Output

Write the output file named in your task with the Write tool. One record per item, in input order, separated by a line `=====`:

For a `change` item:

```
=====
id: <item id>
verdict: usable | partial | incidental | different | ambiguous
before: <line range in the BEFORE listing that shows the slow occurrence, e.g. 14-31; several ranges separated by commas; - if none>
after: <line range in the AFTER listing that shows the same place resolved; - if the code was removed or none>
note: <one sentence: what the change actually did here>
```

- `usable`: this function's change is the family's change, and the marked lines show the slow occurrence before and the resolved one after.
- `partial`: the family's change was applied only in part, or the after side still has a remaining occurrence. Mark what was resolved.
- `incidental`: the function was touched by the commit but does not show the family's technique (a helper, a signature change, a moved line).
- `different`: the change here is a real optimization, but a different one than the family describes. Say which in the note.
- `ambiguous`: you cannot tell from the code.

For a `candidate` item:

```
=====
id: <item id>
verdict: applies | already | no | insufficient
lines: <line range of the relevant occurrence, or ->
failing: <for "no": which precondition fails or why the evidence is absent; otherwise ->
note: <one sentence>
```

- `applies`: the before-shape is present, the preconditions hold as far as the function shows, and the change would be worthwhile.
- `already`: the code already does what the family recommends.
- `no`: the family's change does not apply.
- `insufficient`: it might apply, but deciding needs context outside the function (callers, sizes, how hot it is).

Be strict. A family's change applies only when its evidence is in the code and its preconditions hold. Shared vocabulary is not evidence.

Reply with only the counts of each verdict.
