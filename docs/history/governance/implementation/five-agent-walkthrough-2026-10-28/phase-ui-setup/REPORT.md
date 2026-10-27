# AI setup in one retained specialist workspace

The fresh five-agent walkthrough source audit found that non-Brief **Review AI setup** still created a native modal dialog, while Brief had inline approval. This phase replaces that modal with one fixed view inside the existing Research or specialist work pane. The main conversation/composer remains mounted. **Back to work** restores the previous work/source view, scroll and focus.

## Executed scope

The user explicitly authorized autonomous five-agent UI/UX repair, one elegant chat, no expanders and disabled live actions. Root delegated this bounded correction after the concrete modal finding. [SCOPE.md](SCOPE.md) records its before/after and exclusions.

- `web/src/agents/ai-setup.js` creates a section, not a dialog. It retains the existing exact provider-data review and approval API. Opening or checking setup performs only current native reads; approval starts no inference, research, supplier exchange or purchase.
- The same-case/task/source-digest/provider-binding combination binds retained review wording and terms. A different snapshot does not silently inherit approval consent. Case/task changes withhold late reads and cannot submit a stale review or reopen another case after approval completes. Transport failures retain wording and never retry automatically.
- The original work/source view remains in the DOM. Approval restores it before the normal refresh captures the retained view, then remounts the setup view after fresh state. Permission-review input has separate custody and does not masquerade as a native case edit. Fixed work navigation is respected when setup is reopened.
- `web/src/agents/ai-setup.css` styles this bounded region in the existing cream/ivory/navy theme. Root owns its stylesheet link, app polling retention and main-composer dirty-state integration.

## Phase self-audit and checks

Two exact predecessor files are retained under `before/` with [BEFORE-SHA256.json](BEFORE-SHA256.json). The new stylesheet had no predecessor. [CHANGE.patch](CHANGE.patch) isolates the correction; [SOURCE-SHA256.json](SOURCE-SHA256.json) pins the three source/test files.

**32 focused tests passed**, zero failures, plus syntax checking. The set covers AI setup, conversation presentation and research experience. New behavioral tests invoke the actual bound setup controller and prove fixed-pane mounting, retained composer/file identity, source/work scroll restoration, exact snapshot-bound review retention, exact native approval payload, no implicit model/research action, late case/task read and approval custody, visible no-retry failure and navigation return behavior. Existing Data Owner/terms, blocked-send, draft/retry identity and sign-out tests remain passing. See [CHECKS.json](CHECKS.json).

Native permission/control behavior and exact approval fields remain unchanged. No backend edit, native API invocation, browser interaction, service restart, provider call, collection, supplier action, purchase, external sharing or deployment occurred in this delegated source phase. Root owns actual native Codex verification and the final complete suite/build.
