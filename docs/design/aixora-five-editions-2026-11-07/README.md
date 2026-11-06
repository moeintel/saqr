# AIXORA · five editions, one portrait A4 architecture

The user followed the five-edition review with: “u need to find way archicire 1 a4 vertixcal,”. The current editable workbench implements that bounded presentation change. All five editions now use **A4 portrait throughout**, with their complete architecture on page 3. Strategic Brief and Investment Memorandum have six pages; Systems Atlas, Operating Blueprint and Research Prospectus have seven.

Open [the workbench](index.html), or run `python3 serve.py` here and visit <http://127.0.0.1:4411/>. The server is loopback-only, read-only and restricted to the review/source/font dependencies; it does not proxy 4363.

## Portrait composition

This is a new page composition rather than a reduced A3 image. Four numbered stages run vertically: customer requirements/infrastructure, control plane, two native execution paths/shared fleet, and measurement/re-evaluation. The orchestrator sits above its three specialists, beside five shared services. Compact arrow sequences distinguish the inference request path from training submission. Both explicitly reach L6/G0–G7. Supporting layers remain separate from request hops. Independent checks, high-impact human approval, failure return and feedback are visible. Research comparisons and the product horizon are separate from runtime flow.

Repeated phrases are consolidated. For example, the inputs appear once; profiling and inventory refer to them. Technical labels use standard compact forms such as HW/SW, while duties remain explicit. Display copy is **not claimed to be word-for-word original prose**. The coverage panel exposes each of the 51 compact entries beside its preceding detailed wording and source. All original concepts, exact TP/replica examples, parallelism names, compatible technologies, study controls, hardware conditions and future boundaries remain represented. The full source manuscript is still available through the source viewer.

`portrait.js` owns the compact display and its 51-entry crosswalk. `portrait.css` owns the A4 layout. `architecture.js`, its original detailed inventory and the preceding A3 renderer remain unchanged. The previous review is preserved at commit `d4556faa`; [A3_REVIEW.md](A3_REVIEW.md) and [VERIFICATION.json](VERIFICATION.json) retain its historical audit. The prior A3 size is not the current format. All six original references, exact formal research question and 21 core topics remain in every full edition.

## Checks and scope

Run `node verify.mjs` for five-edition coverage, all 51 IDs, 54 technical term checks, protected hashes, formal question and exact references. The A4 checks are recorded in [A4_VERIFICATION.json](A4_VERIFICATION.json). The 226 protected governance/core/study fingerprints, original AIXORA manuscript/header, Master v3.1 and architecture-style assets remain unchanged.

All 33 page bodies are checked for overflow after the format change. All five portrait maps are visually inspected, including arrows, small technical labels, lower study/horizon blocks and footer clearance. The map is a compact technical page: component copy is 11 CSS px (8.25 pt at physical size), with larger stage headings and smaller secondary metadata. Reading view offers larger reflowed screen text. No claim is made that a physical printed copy or PDF export has been checked during this design revision.

This review changes only this directory. Main, the private app on 4363, original wording/source custody, Saqr behavior, private facts, permissions, allowances and study protocols are untouched. No model/GPU execution, supplier action, remote publication or PDF generation is included. After the user settles a design, PDF pagination/readability will be verified in the authorized export workflow.
