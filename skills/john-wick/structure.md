# Structure and reachability

## Speculative abstractions

Sweep `rg -ni 'facade|provider|strategy|factory|adapter|manager|registry|base[A-Z]|interface |protocol |trait '`. Follow a production operation through every delegation. At each hop name what changes in representation, policy, lifetime, isolation or dispatch. Inspect composition roots and external implementations.

Confirm an abstraction when it only forwards identical arguments and results, adds repeated edits or obscures ownership, and no active boundary requires it. One implementation alone is insufficient. Preserve real plugin seams, dependency inversion, transaction boundaries, instrumentation, platform isolation and public compatibility.

Example: controller → service → manager → helper all forward the same request. Inline one redundant private hop at a time toward the layer owning the decision. Verify the public call, exception identity, transaction scope and dependency wiring. Report the chain and the responsibility retained at each surviving boundary.

## Boolean modes and sprawling options

Sweep `rg -ni 'options|config|flags|skip[A-Z]|force[A-Z]|allow[A-Z]|[,(] *(true|false)\b|\*\*kwargs'`. Enumerate actual caller combinations, defaults and precedence across wrappers. Classify combinations as meaningful, unreachable or contradictory. Route time-dependent combinations to implicit state machines.

Confirm when unrelated modes demand different arguments, invalid combinations are accepted, or meaning depends on hidden precedence. Reject orthogonal switches whose combinations are valid. Example: save(dryRun, publish, overwrite) silently publishes during a preview. Separate preview from commit, or use explicit variants with required payloads. Keep public adapters until consumers migrate. Check every observed variant, omitted arguments and conflict handling. Report a minimal conflicting call and the intended contract.

## Abandoned paths and incomplete migrations

Sweep `rg -ni 'legacy|deprecated|old[A-Z]|[A-Za-z]V[12]\b|fallback|compat|feature.?flag|TODO|FIXME|no.?op|notimplemented'`. Compare old and replacement implementations, imports, exports, registrations, feature toggles and manifests. Check reflection, string lookup, editor scenes, serialization, scheduled jobs and consumers outside the repository. Treat missing evidence as uncertainty.

Confirm obsolescence only with a reachability argument covering supported configurations and compatibility windows. Distinguish an unreachable implementation from a live path still calling a stub. Reject dormant rollback paths, active migrations and public APIs without deprecation evidence.

Example: an old exporter is unreferenced in source but a saved workflow loads its type by name. Preserve the reader or migrate persisted IDs first. For proven dead private code remove wiring, flags and stale documentation together. Verify clean startup, old fixtures, alternate builds and the replacement entry point. Report roots checked and any unresolved dynamic references.
