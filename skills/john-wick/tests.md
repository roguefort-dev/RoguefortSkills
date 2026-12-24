# Tests and verification

Read tests as evidence throughout the sweep. In this pass the tests and their runners are themselves in scope.

## Tests that cannot catch the defect

Sweep `rg -ni 'mock|stub|spy|fixture|snapshot|assert.*(defined|notnull|true)|toBeTruthy|toHaveBeenCalled|doesNotThrow|expect.*any'`. For each claimed behavior identify the real code executed, independent oracle and observable boundary. Look for expected values computed by production helpers, overwritten mock implementations and tests that assert only a constant or invocation.

Confirm with a counterexample that violates the named contract while satisfying the assertion. Example: a permissions test checks only that a boolean came back. Returning true for everyone would pass. Test allowed and denied outcomes with independently chosen inputs. Preserve intentional shape checks and contractually significant interactions such as a single durable write.

In fix mode use a temporary isolated copy to flip a predicate, remove a side effect or substitute a constant. Prove the relevant test fails for the intended reason and passes on clean code. Never mutate the user’s working copy for a probe. Report the surviving change, missing observation and smallest behavior assertion.

## Weakened checks and fixture-specific fixes

Sweep `rg -ni 'skip\b|xfail|\.only\(|pending|ignore|updateSnapshot|tolerance|timeout|NODE_ENV|TESTING|PYTEST_CURRENT_TEST|isTest|fixture|golden'`. Compare changed checks against the last intended contract, including test selection, enabled platforms, mocks, tolerances, snapshots and runner exit status. Search production code for literals unique to failing fixtures. Read history before claiming a check was weakened.

Confirm an intended failure that no longer runs, a broader acceptance range without a contract change, or a branch that recognizes an example instead of implementing a rule. Reject documented contract updates, justified numerical error bounds and test-only adapters outside production. Example: sorting succeeds only for the sample IDs. Replay a permutation, renamed IDs, ties and empty input through the real entry point.

Restore the independent oracle first. Capture the old failure on the original code, fix the shared production behavior and run the same check unchanged. If requirements changed, establish the new oracle independently and explain why. Verify the runner actually collected the tests. Report the old and new detection conditions and a neighboring input.
