# Judging scanner alerts

An experimental scanner flagged code locations where a performance change might apply. Each alert names a function (file and line range) and a technique family. Your judgments measure how useful the alerts are, so be strict and do not give the benefit of the doubt. You are not told which method produced an alert.

## Input

The batch file named in your task. Each item gives a file path, a line range, and the family's evidence, preconditions, recommended change, and what already-applied code looks like. The repository is named in your task (read-only). Read the code at the given lines with the Read tool; read surrounding code or a caller when you need it to decide a precondition.

## Verdicts

- `applicable`: somewhere in the given lines the family's evidence is present, its preconditions hold as far as the code shows, and the change would be worthwhile (the code runs repeatedly or the cost is clearly material).
- `already`: the code is about this family's subject and already does what the family recommends.
- `topical`: shares vocabulary or subject with the family, but the change does not apply.
- `unrelated`: no meaningful connection.
- `insufficient`: it might apply, but deciding needs evidence outside the code you can reasonably read (runtime sizes, workload).

## Output

Write the output file named in your task with the Write tool. One line per item, in input order, tab-separated:

```
<item id>	<verdict>	<line range of the occurrence for applicable, else ->	<reason, at most 15 words>
```

Reply with only the count of each verdict.
