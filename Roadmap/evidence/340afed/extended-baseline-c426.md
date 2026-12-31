# C426 extended-conformance baseline

This is a product-baseline diagnostic for `C426`, not an extended-profile pass.
It runs the unchanged transcript case against the exact candidate and pinned
reference PostgreSQL savers with PostgreSQL 16 (`server_version_num` 160016).
The runner's socket guard records no blocked outbound attempts on either side.

Both product savers fail the same step:

```text
step 0: expected invalid, got None
```

The candidate/reference baseline comparator passes because the outcomes match.
Both receipts explicitly keep `extended_profile_passed: false`; no isolated
test-only transcript extension is installed. C426 therefore remains open until
the extended fixture rejects a carried pointer to an unknown transcript and
the subsequent read returns an empty transcript with `has_later_entries=false`.

- [Candidate baseline receipt](C426-baseline-candidate.json)
- [Reference baseline receipt](C426-baseline-reference.json)
- [Matched-baseline comparison](C426-baseline-compare.json)
