# Portfolio selected-record navigation custody

The user expanded the autonomous UI audit to all app screens. Root assigned this bounded correction after an independent source audit reproduced lost portfolio selection on Back/refresh.

Before: selecting a Cases, Quotations, Evidence or case-linked Suppliers row saves a selected-record view only in memory. Its URL omits record identity until its tools are opened; Back/refresh loses that view.

After: normal portfolio URLs retain exact selected record ID. Boot/Back restore that ID through the existing filtered native list/read paths. Restoration reads at most five additional native pages, stops on end/repeated cursor/navigation/edit/source error, and shows a visible not-in-loaded-results state instead of guessing or silently discarding selection. Native Load more can continue this exact restoration. Automatic list replacement is held while a selected record is read, with an honest visible notice; explicit Refresh saved state performs the existing native recheck and bounded restoration without creating a new history step. Explicit filter/category/directory changes clear the old selection. Search/filter/access/dirty and late-response guards remain binding. No new backend endpoint, fuzzy lookup, whole-directory fetch, model call or authority is introduced.

Owned shared files: web/src/app.js portfolio expansion, URL/boot/popstate restoration and related selection resets; existing portfolio-inline test harness for the added URL dependency; new focused web/tests/portfolio-navigation.test.js. Source predecessors are preserved before edits. Other source/stylesheet edits belong to root/other agents and must not be rewritten. No native runtime state, source permissions, allowances, live actions, restart, deployment, proposal/lock/history/export changes.

Verify route and selection custody for all four portfolio pages, no duplicate history on restoration, preserved scope, finite/repeated-cursor paging, visible missing records and cancellation/edit/late-response behavior. Root owns the final full frontend build and Codex browser proof.
