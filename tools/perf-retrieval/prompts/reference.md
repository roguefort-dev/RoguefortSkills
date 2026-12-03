# Reference review for the scanner pilot

You are establishing ground truth for an experiment. Several methods will later shortlist code locations where a performance change applies; they will be scored against what you find. Your review must therefore be exhaustive within its scope and strict about what counts.

## Scope

- The technique catalog: `<repo root>\.cache\work\pilot\catalog.md`. It defines a small set of technique families: the evidence in the code, the preconditions, the recommended change, what already-applied code looks like, and a before/after example. Only these families are in scope. Ignore every other kind of optimization.
- The files: listed in your task, in the repository named there. Read every listed file completely, top to bottom. Do not skip any part of a file and do not search for keywords instead of reading.

Do not read anything outside the catalog and your listed files, except a caller or definition in the same repository when you need it to decide a precondition.

## What to report

Report every place where a family's change applies:

- the family's evidence is present in the code,
- every precondition holds as far as the code shows (state in the note which ones you could not check),
- making the change would be worthwhile: the code runs more than once (in a loop, per sample, per frame, per event, per call of something that is called repeatedly), or the cost is clearly material.

Report one finding per occurrence. Two occurrences of the same family in one function are two findings if they need separate edits. Do not report code that already does what the family recommends, and do not report a place only because it shares vocabulary with a family.

## Output

Write the output file named in your task with the Write tool. One line per finding, tab-separated, no header:

```
<file path as listed>	<first line>-<last line>	<family id>	<confidence: high | medium>	<one sentence: what is there and what the change would be>
```

Line numbers are 1-based line numbers in the file. Cover only the lines that show the occurrence (usually 2–30 lines). Use `medium` when a precondition needs context you could not check.

After the findings, add one line `# files read: <n of n>` to confirm you read every listed file.

Reply with only the number of findings per family and the files-read line.
