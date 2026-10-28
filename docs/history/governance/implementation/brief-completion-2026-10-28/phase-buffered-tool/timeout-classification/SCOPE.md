# Preserve the timeout category

Review after the first v14 freeze found a concrete wording compatibility issue: replacing the exception class with the safe deadline_exceeded code also removed the timeout wording consumed by the existing Model Service and humane UI error category. The parent was notified before editing.

This refinement changes only the v14 TimeoutError prefix to the fixed text “Configured model request timed out” and adds a native assertion for error=timeout. Safe phase/reason fields, protocol, accounting and all bounds remain unchanged. Previous source, test and frozen hashes are preserved here.
