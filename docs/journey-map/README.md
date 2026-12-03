# Saqr technical journey mind map

This is the professor-facing **derived implementation explainer** for Saqr — Autonomous Sourcing Intelligence. The formal research title remains *Autonomous Supply Market Research and Commercial Sourcing*. The adopted [v0.10 manuscript](../reference/fall-2026-successor-v0.10/proposal.txt) and [26-page publication · Architecture r1](../reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf) are current editorial/product authority. The [locked original 19-page proposal](../reference/fall-2026/saqr-fall-2026-final.pdf) retains its independently frozen academic scope; [Implementation status](../implementation-status.md) owns actual results and missing evidence.

Open [index.html](index.html) from the repository in a browser. It works offline: CSS, JavaScript and embedded content are local. Click a role or nested tool; keyboard Enter/Space also selects it. Technical contracts, the 16-topic proposal and historical detail crosswalk and evidence boundaries follow the main map. Relative source links require the repository alongside this directory.

The map has **four role containers**. Research and Qualification are **two separate, independently usable tools inside Supplier Intelligence**. The human buyer decision sits outside the four-role contract. Direct specialist entry and explicit finite Lead delegation remain distinct; diagram arrows do not imply concurrency or a mandatory full workflow.

## Successor edition · source-update-r3

This local C01–C06 correction candidate explains accepted main `023eee74604645966c9115948aa8fbf453d86629`; acceptance of this projection is pending. [Current closeout status](../refactor-closeout.json) owns the current gate/source/publication status. [Semantic review](SEMANTIC_REVIEW.json) records all 20 stale-source investigations, function mappings and retained diagram relationships; regenerating hashes alone is not acceptance. The [complete predecessor archive and custody record](../history/journey-map/2026-11-03/EDITION.json) preserve all nine original files. The old `VERIFICATION.json` remains exact dated predecessor evidence, not a successor browser claim.

## Files

| File | Purpose |
| --- | --- |
| `content.json` | Editable technical explanations, evidence boundaries and current v0.10 / historical Master / code crosswalk. No private case snapshot. |
| `build.py` | Standard-library-only generator and source/semantic checks; no app imports or network/provider calls. |
| `map.svg` | Generated editable vector journey; nested role/tool structure is machine-checkable. |
| `index.html`, `styles.css`, `journey.js` | Offline interactive explanation; read-only selection, no runtime controls or storage. |
| `SOURCE.json` | Adopted manuscript/current PDF, original frozen proposal, semantic review/predecessor custody, role ownership, authoring hashes and referenced source-file hashes. |

## Rebuild and check

Run from the repository root:

```sh
python3 docs/journey-map/build.py
python3 docs/journey-map/build.py --check
node --check docs/journey-map/journey.js
```

The builder verifies locked proposal, historical Master and style bytes, the exact four-role contract, all five specialist capability owners, nested Research/Qualification placement, cited current manuscript and historical Master headings, all 20 reviewed source identities, exact predecessor archive, existing source files and absence of private-case/runtime markers. `--check` also rejects stale generated files/manifests. These are documentation checks, not functional sourcing or independent evaluation results.

When the approved proposal or implementation changes, review the explanations and crosswalk before rebuilding; a fresh hash alone does not prove semantic accuracy. Keep the approved source lock intact. The role labels come from `backend/src/saqr/contracts/agent_roles.json`.

## Scope and limits of this revision

The original edition followed the approved nested Qualification design and repository journey-map request. The source-update-r3 successor is limited to the C01–C06 reconciliation: current authority, all 20 changed source references, financial controls, current request profiles and implementation/evidence status. Its original geometry, interactions, four-role ownership and feedback relationships remain preserved. The earlier private SOW preview is preserved separately outside Git; none of its case data, runtime identifiers, keys, database files or screenshots is included here.

This changes explanatory documentation only. It does not revise the Master, role contract, study protocol, native guides, application behavior, branding, live configuration or permissions. Collection and optional ranking stay separately gated; live Outlook engagement/notices remain Phase 2; buyer authority is final. No inference, crawling, message, purchase, restart, deployment, push/merge or PDF export is authorized by the map. PDF production waits for approval of the current design.

Independent quality, ACC benefit, target deployment/capacity, full cost, main study runs and faculty acceptance remain unproven. Keep software evidence and research acceptance separate.

[Historical predecessor verification](VERIFICATION.json) records the original edition’s source, ownership, browser and focused role checks; it is not a current-successor result. It is documentation/engineering evidence, not an independent research result.
