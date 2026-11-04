# Agentic Inference Autopilot · Capstone

Added on 4 November 2026 at Abu Jafar's request. This is a separate startup architecture design, not a replacement for Saqr or an amendment to its Master or studies.

Approved scope: rename the AI Project sidebar entry to **Fall 2026 Project**, place **Capstone** directly underneath, and display the supplied eight-stage architecture with the same template and styling inside the pages. The user's follow-up explicitly superseded the initial request for a seventh tile. The six existing Fall 2026 tiles and browser ordering stay intact.

Before: one AI Project sidebar entry with six document tiles. After: Fall 2026 Project retains those six tiles; Capstone opens a separate native document panel at `/src/ai-project/index.html#view=projects&project=inference-autopilot`.

Editable source: [`capstone.js`](../../../web/src/ai-project/capstone.js). Content and page allocation are explicit data; all eight supplied stages occur once in five pages. The overview and final feedback link navigate to the detailed stages. The source preserves the requirements, agents, shared services, evaluation, governed deployment, serving paths, eight GPUs and continuous-learning loop. The testbed/integrations remain unverified specifications.

The reader loads the **actual existing** [`publication.css`](../../../web/src/ai-project/assets/publication-v3.1-r3/publication.css), preserving paper dimensions, fonts, heading hierarchy, tables, running headers and folios. [`capstone-paper.css`](../../../web/src/ai-project/capstone-paper.css) adds only the overview/feedback and GPU row; [`capstone.css`](../../../web/src/ai-project/capstone.css) scopes the native sidebar-project layout. Shared shell/navigation and boot code synchronize both entry points and preserve the unsaved-work guard and safe return path.

Previous code remains in Git at `f761483ebadb97d404d69b96d38b2937dc284836`. No canonical proposal, existing publication source/PDF/SVG, protocol, role contract, source permission, case record, operational configuration or backend business logic is changed. The historical academic `project=capstone` route remains intact. No infrastructure actions, API/model requests, training, rentals or PDF production are introduced by the capstone reader. The outer viewer retains its existing local authentication, preference and runtime-status reads.

Verification: focused sidebar/route/content tests, existing six-tile tests, web syntax/full suite/build, and browser inspection of all five papers and stage links. Software/layout checks do not establish infrastructure readiness or faculty acceptance.
