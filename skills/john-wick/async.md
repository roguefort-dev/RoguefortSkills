# Asynchronous ownership

## Stale completions and duplicate effects

Sweep `rg -ni 'await |\.then\(|launch\(|Task\.Run|async |debounce|throttle|switchMap|useEffect|watch\(|onChange|fire.and.forget'`. List all triggers, the identity captured before each wait, write destinations and invalidation events. Include error and finally paths, cache hits, repeated mounts and both direct and observer-triggered writes.

Confirm with a legal ordering. Start A, start B, finish B, then finish or fail A. Can A overwrite B, clear B’s loading state, report an obsolete error or perform a second write? Reject commuting operations or intentionally independent requests. Determine whether the contract is latest-wins, ordered delivery, coalescing or independent completion.

Example: an old search replaces newer results. Bind commits to the active request identity, cancel obsolete work where supported and guard finalization too. Move one-shot user actions to a single owner. Use controllable promises or a test scheduler to replay both orders, same-key repetition, cancellation and disposal without sleeps. Report the exact interleaving and unexpected write.

## Resource lifetime gaps

Sweep `rg -ni 'addEventListener|subscribe|observe\(|setInterval|requestAnimationFrame|connect\(|new Worker|createBuffer|allocate|acquire|dispose|unsubscribe|release|finally|defer|using '`. Pair each acquisition with its owner, release identity and every exit. Check partial initialization, exceptions, replacement, cancellation, hot reload and ownership transfers.

Confirm a path that loses a live resource, releases it twice or uses it after release. Reject borrowed handles, bounded reusable pools and process-lifetime registrations with proven ownership. Example: removal uses a fresh lambda and leaves the original handler attached. Retain the exact subscription token or use a scoped lifetime. Exercise setup → teardown → setup and fail after each acquisition. Count live handles, callbacks and outstanding jobs after draining. Report the unbalanced path and measured count.

## Layered retries and repeated writes

Sweep `rg -ni 'retry|backoff|attempt|timeout|resubmit|redeliver|reconnect|poll|idempot|while *\(true\)'`. Include SDK defaults and queue redelivery. Calculate the maximum physical attempts per logical operation, including the first attempt at each layer. Trace cancellation and ambiguous completion.

Confirm overlapping retry owners or an operation that can commit twice after an acknowledgment is lost. Reject retries of distinct operations with independent budgets. Example: three client attempts inside three job attempts yield nine physical calls. Give one layer the total budget, preserve cancellation and reconcile or deduplicate writes using an operation identity recognized by the receiver. Simulate failure before commit, lost acknowledgment after commit and permanent rejection locally. Assert bounded attempts and exactly the intended durable effects. Report the budget and duplicate-effect trace.
