# Exact requirement meaning in compact Brief rows

Compact summary values and confirmation selection descriptions now expose explicit matching meaning: **At least** for gte, **At most** for lte and **Includes** for contains. Both locations reuse one small display helper and the existing rule label mapping. Equals remains implicit. Exact fact values and units retain their escaping; booleans and zero remain intact.

Only supplier requirements with the exact boolean mandatory=false receive the subtle **Preference** marker through the existing metadata style. No operator or mandatory status is inferred from labels. No rule, exact field diff, checkbox identity, selection/version guard, source, citation, usage or native action changes. No CSS was added.

The existing compact-summary sentence in architecture, runbook and the shared native guide now mentions visible bounds/preferences. Their complete current v9 edition is preserved along with the renderer/test predecessors. Other wording and v9 experiment/pending-result caveats remain unchanged.

Verification:129 focused tests, all994 frontend tests, syntax, build and scoped diff checks pass. One semantic regression checks both summary and selection descriptions with neutral labels, explicit bounds, optional preferences, false, zero, complete values and escaping. No CSS-mirroring tests were added. Built renderer and guide match frozen source. Root owns actual rendered confirmation and the independent full backend run; this phase performed no native, browser, model, provider or runtime operation.
