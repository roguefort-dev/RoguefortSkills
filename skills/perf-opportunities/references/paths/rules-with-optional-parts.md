# Rules with optional parts

Problem: Run small checks for each hit; a check has up to five parts (smallest place, largest place, bytes to compare, a report, a switch to set), and any of them can be missing.

Search words: bytecode, interpreter, flags, regex

## Versions

- **A**: one function that asks for each part whether it is there
- **B** `postgresql-034`: each check is translated into a list of steps for the parts that it has; a loop with a switch runs them
- **C** `postgresql-034` + `sqlite-140`: the same, without steps that cannot change anything
- **D** `postgresql-034` + `sqlite-140`: the same, with own steps for a single byte and for "report and end"
- **E** `postgresql-034` + `sqlite-140` + `ppsspp-282` + `flycast-018`: the same steps, but each is a function that calls the function of the next step through a table. Not if the compiler does not turn a call at the end of a function into a branch: the stack then grows with every step.
- **F** `postgresql-034` + `sqlite-140` + `ppsspp-282` + `flycast-018` + `bevy-084` + `ares-037`: the same, and the address of the function stands in the step itself. Not if the compiler does not turn a call at the end of a function into a branch: the stack then grows with every step.

## Go straight to

- shape: all kinds of checks, or all checks alike: **A**. Gain over B 1.17-1.44x, C 1.13-1.46x, D 1.11-1.44x, E 1.02-1.25x, F 0.99-1.22x.
- shape: most checks compare one byte and report: **E** (`postgresql-034` + `sqlite-140` + `ppsspp-282` + `flycast-018`). Gain over A 1.18-1.25x, B 1.56-1.57x, C 1.40-1.41x, D 1.21-1.23x, F 1.00-1.04x.
  - If the compiler does not turn a call at the end of a function into a branch: the stack then grows with every step: **A**. Gain over B 1.26-1.33x, C 1.12-1.20x, D 0.99-1.03x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `expression-for-each-row` if the parts are the operations of an expression over a row.
- See the path `formulas-on-a-stack-machine` for longer programs with values on a stack.
- A list of steps with a switch (B to D) was slower than the plain function in nearly every case.
- Measured with 2,000 checks, and with 20 for a mix of all kinds; a check had at most six steps.
