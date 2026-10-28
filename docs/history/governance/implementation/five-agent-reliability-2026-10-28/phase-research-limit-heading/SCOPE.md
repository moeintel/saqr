# Research editable-limit heading

Root reproduced a stale Research heading during the native walkthrough: the buyer changed the request input from 16 to 4 and the value correctly survived AI setup review, while the heading still repeated the originally rendered `16 total case requests / 15 initial minutes`.

Before: the interpretation form heading duplicates mutable initial limit values from its render-time summary. After: that heading contains only `Case research limits` for goal-first cases or `Reply allowance` for legacy cases. The labeled native/editable inputs remain the source for actual request/time values. The separate research-plan live summary and native request/deadline/allowance logic are unchanged.

Exact production change: one heading in `web/src/agents/research.js`. Focused regression/update scope: `web/tests/research-experience.test.js`; exact predecessors retained. Verify initial and saved/native fields retain their values, goal-first and legacy headings contain no duplicate numbers, and existing AI-review draft/limit retention and live-plan synchronization tests still pass. Run focused frontend tests, syntax and build. No backend, native action, provider request, browser action, restart, permission or allowance change, layout/theme, new control, deployment, collection, supplier contact, purchase, private sharing, export or protected-source change.

The user's standing autonomous UI repair request and root's explicit bounded delegation authorize this correction. Root owns the continuing actual native flow and final broad check edition.
