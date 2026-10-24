# Inline agent workspaces — approved UI revision

The user requested opening agents elegantly within the same page. Command now retains its dashboard and five cards, with a single workspace beneath them. Existing case tools and event listeners are reused. Agent changes update the panel without rebuilding the map. Role changes keep the same case; ordinary case overview remains available through its explicit link.

Required frontend checks pass: syntax check, all 140 tests and build. The focused tests cover all five inline starters, one shared case host, retained dashboard cases and existing persona selection. `git diff --check` passes.

The browser audit covers all five starters and saved-case roles; draft retention; unsaved-edit confirmation cancellation/acceptance; Back/Forward; deep-link reload; closing; region retention and shared dark appearance. One original case node remains attached, with no second HTML document or popup for an agent. No sourcing data or model calls were changed. Screenshots remain outside the repository.

Previous code is preserved at the recorded base commit. The locked proposal, academic content, exports, branding, backend, model/search methods and supplier-action permissions are unchanged. Final primary-app verification and merge are recorded in the chat.
