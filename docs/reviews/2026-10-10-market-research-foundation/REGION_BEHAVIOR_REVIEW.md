# Market Research · getting started and location

**Status:** Current behavior verified in code. Recommended behavior is a separate proposal, not an approved functional change.

## The intended entry experience

1. Open Market Research and describe what you want to learn. You do not need to complete the full sourcing flow.
2. Saqr shows an editable interpretation: the goal, specific purchase, relevant category, known location and important unknowns. A confirmed case requirement remains protected.
3. Ask one useful question when an unknown would change the search. For local supplier discovery, ask where the supplier must be able to work or deliver. A location-independent market overview can begin without a city.
4. Show the investigation and finite allowance; the buyer starts work. Missing dates or purchase budget need not block general discovery, but availability, price and fit conclusions remain limited.
5. Investigate, show actual activity, return supported findings and keep the same saved case for follow-up.

## Current code versus recommended behavior

| Situation | Current behavior | Recommended behavior |
|---|---|---|
| Start directly | Required task name and description; optional typed delivery area. The description is not interpreted for a location on this path. | Describe the goal once; propose an editable interpretation using the existing language-understanding boundary. Do not add a separate AI call just to extract a city. |
| “Find film production companies in Abu Dhabi” | If the standalone area field was empty, the research page still requires a typed area. | Recognize Abu Dhabi in the request, show it visibly and let the buyer correct it. |
| Continue an existing case | Use the saved investigation location or the saved case jurisdiction. | Keep that context. Ask about a material conflict with a new request; do not silently edit confirmed purchasing requirements. |
| Command map set to Dubai | Filters displayed case records only. It does not fill the new task or research area. | If useful, offer “Dubai · from Command” as a visible editable suggestion. It is not a confirmed requirement. “All regions” is not consent to worldwide research. |
| “Find a company to film our campus” | Research requires a delivery area before starting. | Ask “Where should the company be able to work?” before location-dependent discovery or conclusions. |
| “Explain university film production options” | Research still requires a delivery area. | Allow an overview without a city. Show that local availability and coverage have not been assessed; ask location when a later question needs it. |
| Full Sourcing Brief path | Language interpretation can propose a jurisdiction; the buyer reviews and saves it. | Reuse this principle in direct research while keeping exploratory interpretation separate from confirmed requirements. |

**Delivery area is not supplier headquarters.** A supplier based in Dubai might serve Abu Dhabi. Filter by ability to deliver the work; require a local office only when the buyer asks for it. Do not use device location or infer geography from the email address.

## Bounded future implementation

Required if approved: direct-entry interpretation and review; location provenance in the saved research context; material-conflict clarification; research start contract and backend validation for an explicit location-independent goal; the corresponding form, focused tests and core/page wording. Preserve operating-scope permissions, existing case requirements, usage and external-action gates. Test explicit city, missing city, saved case, conflicting area, map suggestion and a general overview.

Optional and excluded: device geolocation, global search expansion, new provider, category migration, mailbox activation and UI redesign. These are not needed to solve the entry problem.

## Code inspected

- `web/src/cases/desk.js` and `web/src/app.js`: Command browsing filter and direct case creation.
- `web/src/agents/workspace.js` and `web/src/agents/research.js`: optional standalone area, required research area and saved defaults.
- `web/src/requests/form.js`: interpreted Brief review.
- `backend/src/saqr/contracts/research.py` and `backend/src/saqr/workflows/market_research.py`: required area and start validation.
