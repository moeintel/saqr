# Capstone · Fall 2026 frame alignment

User instruction, 5 November 2026: “should be formatted like fall 2026 project (the header and master backrougn and the a4)”. This is the bounded authorization for the formatting change and its private-app synchronization.

Before: Capstone forces a white workspace and header, limits the complete frame to a centred 210 mm column, and scales the artwork inside that narrow header. After: it inherits Fall 2026’s cream canvas, full-width header, dotted divider, stationary illustrated rail and fixed A4 paper alignment. Capstone keeps its own title/edition/description and has no Fall document tiles or Explore index. The A4 border takes the same grey rule.

Required synchronization: Capstone CSS, paper CSS, their native cache versions in index/boot/Capstone, current architecture/runbook/reader notes, and the private app on port 4363. The matching editable native preview was checked on port 4406 before activation. Predecessor main source remains at `f656cb1b`.

Excluded: the renderer and SVG, all original Capstone architecture content, the separate unadopted icon/pairing preview on 4405, Master v3.1, Saqr’s core, study protocols, PDFs and six Assignment diagrams, global styling, saved choices and business/runtime permissions. This changes no operational behavior. No PDF export is authorized or generated.

Verification: eight focused Capstone tests pass. Rendered checks at 1,220, 1,422 and 1,920 CSS pixels retain one 210 × 297 mm vector, eight stages, 27 components and eight GPUs with no clipped labels or horizontal overflow. Deployment evidence is recorded separately after the closed cutover.
