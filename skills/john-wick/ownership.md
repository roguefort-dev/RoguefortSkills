# Ownership and duplication

## Duplicate rules

Sweep by domain nouns and outputs as well as names. Start with `rg -ni 'normalize|canonical|format|parse|validate|sanitize|resolve|calculate|convert|eligible|can[A-Z]'`. Search repeated constants, messages and units. Follow equivalent inputs through UI, API, worker, import and background jobs. Use structural or vector matches to discover renamed copies. Compare behavior manually.

Confirm when one policy has multiple independent implementations and a change would have to land in lockstep. Build a table of inputs, units, rounding, failures, outputs and call sites. Find the smallest distinguishing case. Reject independent policies that happen to look alike, generated mirrors and independent test oracles. Different runtimes may need shared contract vectors instead of shared code.

Example: preview rounds a discount per line while checkout rounds the total. Establish the intended rule from the existing contract before choosing either. Move the policy to its actual owner, keeping formatting in adapters. Run the same table of half-unit, negative and empty cases through each path. Report the two locations, policy owner and first divergence.

## Local patches for shared defects

Sweep `rg -ni 'workaround|special.case|hotfix|hack|temporary|forceUpdate|forceRefresh|setTimeout|sleep\('` and recent fixes around the same symptom. Trace every producer forward and each compensation backward to the first point where the invariant fails. Include alternate input modes, cached results and restore paths.

Confirm when downstream code corrects a bad upstream value and another consumer can still observe it. Reject genuine protocol adapters and documented device quirks with narrow boundaries. A timeout alone proves nothing.

Example: dragging repairs an invalid coordinate but keyboard movement and paste still save it. Reproduce each route, enforce validity at the shared mutation boundary and remove the compensation once callers agree. If no owner exists, extract one narrow operation. Report the first bad write, downstream repairs and bypasses. Verify each route without the compensation.

## Mirrored and stale data

Sweep `rg -ni 'derived|computed|selector|useEffect|watch\(|subscribe|invalidate|dirty|memo|cache|syncFrom|copyFrom'`. Draw the write and invalidation graph for every duplicated value. Include cache keys, identity changes, mutation in place and undo. Use the implicit-state pass for lifecycle transitions rather than counting them twice.

Confirm with a legal edit sequence that leaves representations inconsistent. Reject intentional drafts, historical snapshots and caches with a complete invalidation contract. Example: a list updates but its copied selected item retains the previous title. Keep the selection ID and derive the object from authoritative data. For expensive projections include every dependency in the cache key or revision. Check update, removal, reorder, undo, reload and first visible frame. Report the missing edge and a replay.
