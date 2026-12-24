# Failure semantics and contracts

## Silent success and fake data

Sweep `rg -ni 'catch\b|except\b|unwrap_or_default|orElse|return (true|null|\[\]|\{\})|sampleData|mockData|demoMode|placeholder|best.effort'`. Trace a real failure to the final display, return code, mutation and persisted state. Inspect release wiring for fixtures. Distinguish an empty success, a partial result, stale data and an actual failure.

Confirm when a caller cannot distinguish failure and proceeds as if work succeeded. Reject intentional optional probes, clearly labeled offline samples and best-effort telemetry with explicit failure policy. Example: a failed list fetch returns an empty list that replaces the last good cache. Preserve cause and last good data, expose the existing failure channel and confine samples to explicit demo mode. Inject empty success, timeout, malformed input, cancellation and recovery. Verify what was written and what the caller sees. Report the first swallowed cause and the resulting false claim.

## Contract bypasses and invented APIs

Sweep `rg -ni 'as any|as unknown|@ts-ignore|type: *ignore|noqa|eslint-disable|pragma warning|allow\(|unsafe|dynamic\b|getattr\(|hasattr\(|@suppress|!!'` plus new imports, copied declarations and optional method calls. Resolve the exact platform, locked version, exports, call signature and result. Compare real objects with mocks. Check newly named dependencies against trusted upstream documentation before installing anything.

Confirm when a bypass conceals a reproducible mismatch, a fallback masks a missing operation or production references a nonexistent API. Reject proven foreign-function boundaries, version-gated capability detection and justified narrow suppressions. Example: a mock supplies a save method absent from the shipped client. Use the supported operation, validate untrusted input at entry and propagate the established type internally. Verify the real adapter with a local fixture and run the original checker without the bypass. Report expected versus actual contract and version.

## Repeated validation and ambiguous defaults

Sweep `rg -ni 'validate|assert|guard|isValid|isEmpty|coalesce|defaultValue|fallback|\?\?|\|\||orElse|clamp'`. Track where each invariant is established, where it could expire and where absence is converted into a value. Include config precedence and serialization.

Confirm a redundant guard only when every incoming path proves the same invariant and nothing can invalidate it. Flag inconsistent defaults separately. Preserve checks across trust boundaries, mutable aliases, independent services and post-await state changes. Example: a deliberate zero becomes the default retry count in a second wrapper. Normalize once at the owning boundary and distinguish missing from zero. Exercise absent, null, false, zero, empty and malformed inputs where valid. Report the proof chain, the conflicting conversion and checks that must remain.
