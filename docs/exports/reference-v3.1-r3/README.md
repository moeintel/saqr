# Approved editorial publication r3

The user approved this 13-page proposal and 17-page Assignment #2 on 4 November 2026, including the 146 tracked editorial wording changes, PDF export, main integration and closed private-app upgrade. The canonical Master v3.1 and its lock, core, questions, methods, independent study protocols, original covers, six diagram sources and all earlier publications remain exact. The approved editable preview and rubric mapping remain at `docs/design/editorial-publications-2026-11-04/`.

`prepare.py` verifies the approved preview fingerprints and creates the read-only publications. Their explicit page plans are shared with the native app. Frozen browser-rendered article bodies in `proposal-pages.html` and `assignment-pages.html` supply the PDF allocation. Each native contents link follows this physical page order.

Reproduce after verifying the settled page allocation:

```sh
python docs/exports/reference-v3.1-r3/prepare.py
python docs/exports/reference-v3.1-r3/bundle.py
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib UV_OFFLINE=true uv run --no-project --with weasyprint==66.0 --with lxml python docs/exports/reference-v3.1-r3/render.py
python docs/exports/reference-v3.1-r3/finalize.py
python docs/exports/reference-v3.1-r3/verify.py
```

Preparation, bundling, finalization and verification require lxml, Pillow and pypdf. The renderer requires cached WeasyPrint 66.0 and lxml. No key or private runtime configuration is read.

The PDF renderer has three explicit compatibility adaptations: logical spacing becomes equivalent physical spacing; grid columns receive their assigned width so the second-column inset is not deducted twice; block/grid editorial tables become custom elements with the same type-selector specificity and cell roles, avoiding the engine's tagged-table assertion. The parallelism panel uses slightly smaller table margins and 2 px less padding above and below each ledger row to compensate for PDF line wrapping. Type sizes, content, figures, page order and the approved screen layouts stay unchanged. Every PDF text/image box is checked against its page body. These tagged PDFs are not claimed to be PDF/UA certified.

The original SVG covers remain exact. Each PDF overlays the existing exact high-resolution browser rendering of its cover, because the PDF engine does not reproduce the SVG's embedded fonts and mask faithfully. The verifier checks decoded embedded image pixels. All six architecture diagrams remain unchanged vectors; their substantive text labels are checked on the correct PDF page.

Extract the complete submission ZIP before opening either PDF to resolve its relative source/evidence links. Each PDF also embeds the exact source-only archive. The original Assignment archive remains byte-for-byte inside the package. Browser HTML uses modules and may require a loopback static server. No runtime databases, secrets or private case material are included.

`CHECKS.json` records per-page text, diagram labels, tagged structure, exact attachment/package custody, links and unchanged source/protocol fingerprints. These are publication checks; independent study findings, required MoVA acceptance and faculty acceptance remain pending.
