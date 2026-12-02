# Distilling before/after examples for existing technique cards

A technique library holds cards that each describe one optimization technique and cite the commits where it was applied. Your job is to turn cited commits into compact before/after code examples. The examples are used to match other people's code against the technique, so they must be faithful to the real diff.

## Inputs

- Repository: the git clone named in your task (read-only for you).
- Batch file named in your task, tab-separated: card id, commit hash, date, card title, card principle, what the card says this commit did.

## For each row

1. `git -C <repo> show --stat --format="%h %ad%n%s%n%b" --date=short <hash>` to see the message and files.
2. Read the diff: `git -C <repo> show --format= <hash> -- <paths>`. For a large commit read the stat first and then only the files that carry the technique named on the card. Use `-U15` or `git show <hash>^:<path>` when you need more context.
3. Find the place in the diff that shows the card's technique and write one record.

If the commit does not show the technique in code you can excerpt (a docs or build-only change, a pure deletion with nothing to compare, or the diff does not match what the card says), write a skip record instead. Do not force an example.

## Record format

Write all records to the output file named in your task with the Write tool. Plain text, records separated by a line of `=====`, fields in this order:

```
=====
card: <card id from the batch file>
commit: <hash from the batch file>
date: <YYYY-MM-DD>
signal: <one sentence describing the shape of the BEFORE code in language-neutral terms, as something a reviewer could recognise in any codebase and any language>
language: <c | cpp | asm | python | perl | cmake | m4 | other>
file: <path of the main file changed>
function: <name of the main function changed, or - if none>
--- before
<distilled BEFORE code>
--- after
<distilled AFTER code>
```

Skip record:

```
=====
card: <card id>
commit: <hash>
skip: <a few words on why>
```

### The signal

Describe what the slow code looks like, not what the fix is and not what the project does. Good: "a loop that scans a table of strings linearly with a string compare per entry on every lookup". Bad: "curl's option parser was slow" or "should use binary search". No project, file or function names.

### The before/after example

- Take the real code from the diff and cut it down to the lines that show the technique, normally 5 to 25 lines per side. Remove unrelated statements, error handling and comments that do not matter. Replace a long irrelevant stretch with a `/* ... */` line.
- Keep it faithful: the before side is what the code did before, the after side what it does after. Do not improve on the real change or write an idealised version.
- Keep real library names (`memcpy`, `strlen`, `recv`, `malloc`), since they are part of the pattern. Project-specific helper names may stay, but shorten very long ones.
- Both sides must be readable without the repository: include the loop or call site and the few declarations needed to read it.
- If the technique is the removal of work (a call, a copy, an allocation), the after side shows the same place without it.

Reply with only: how many records you wrote and how many were skips.
