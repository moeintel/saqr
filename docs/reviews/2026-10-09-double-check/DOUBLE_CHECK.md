# Saqr double-check — 9 October 2026

**Result: two reproduced defects need correction.** The ordinary checks pass, but they do not cover these cases. This review supersedes the earlier conclusion that the local implementation had no outstanding code issues.

## What passed again

The backend suite passed 88 tests. The web syntax check, 42 tests and build passed. The API and worker are healthy. All four saved cases and their brief, supplier, evidence, quotation, message and document records are unchanged. SQLite integrity is OK, with no foreign-key violations.

The current v1.2 source, its copied proposal and current/archived export hashes match their records. The old v1.1 source and lock and brand asset history remain unchanged. No implementation files differ from the preceding final audit.

The supplied offer still yields 67 priced lines and 30 included components. Its subtotal, management fee and conditional tax reconcile. Unstated currency stays unknown, and the result stays HOLD. The benchmark was checked locally without an external model call.

## Two defects the standard tests missed

| Finding | Current result | Required result |
|---|---|---|
| A zero-total offer ranks incorrectly | With two eligible offers priced AED 0 and AED 100, Saqr recommends the AED 100 offer. Both pass the mandatory conditions. | A genuinely supported AED 0 total sorts before AED 100. Missing totals remain ineligible. |
| Negative or uncertain text passes a required yes/no condition | For a mandatory licence condition, the text `false`, `no` or `unconfirmed` currently passes. A supplier with `false` can receive a decision-ready recommendation. | Confirmed yes passes; confirmed no fails; uncertain text stays evidence needed. |

Both defects are present in the earlier Git baseline as well as the current code. They are real behavior errors, not a failed model call or a problem with the supplied benchmark document.

## Exact proposed correction

The comparison already filters out missing totals. Sort its remaining real amounts directly:

```diff
-    eligible_rows.sort(key=lambda row: row.total or Decimal("Infinity"))
+    eligible_rows.sort(key=lambda row: row.total)
```

Replace the required-condition check that treats any nonempty text as true:

```diff
     elif operator == "true":
-        passed = bool(actual)
+        confirmed = actual if isinstance(actual, bool) else None
+        if isinstance(actual, str):
+            confirmed = {"true": True, "yes": True, "false": False, "no": False}.get(actual.strip().casefold())
+        if confirmed is None:
+            return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, actual, "A confirmed yes/no answer is required", evidence_id)
+        passed = confirmed
```

`PROPOSED_FIX.patch` contains the complete applicable code diff. In-memory copies of this proposed correction pass the reproduced cases, confirmed yes/no checks, unknown-condition blocking and mixed-currency blocking. The running product code has not been changed.

## Bounded approval scope

Required changes are the two backend files above, focused regression tests, a new approval/verification record and a reload of the existing local API and worker after checks. The current versions of both files are preserved in `before/` with hashes in `REVIEW_STATUS.json`.

The SoT already requires these outcomes, so no source, research method, agent name, UI design, navigation, branding or export change is needed. Connecting live search, enabling supplier delivery and evaluating live K2 extraction are excluded from this fix.

The repository's `AGENTS.md` requires: “Preserve the previous version and wait for explicit approval of that bounded change.” Review artifacts may proceed without changing the product. Approval is therefore pending before applying these newly identified corrections.

## Reproduction and remaining limits

Run the read-only probes from the repository root:

```bash
PYTHONPATH=backend/src backend/.venv/bin/python docs/reviews/2026-10-09-double-check/reproduce.py
```

`REPRODUCTION.json` records the current failing outcomes; `REVIEW_STATUS.json` records the checks and candidate verification. These probes do not create cases, use model credentials, call external services or send supplier messages.

Live Market Research remains unconnected. Supplier delivery remains in the local test mailbox. Configured live K2 extraction is not yet benchmark-validated. Passing these local checks does not establish production readiness.
