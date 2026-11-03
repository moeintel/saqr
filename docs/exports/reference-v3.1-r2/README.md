# Master v3.1 publication revision r2

The user approved the restored covers and current layouts on 4 November 2026: proposal 17 A4 pages; Assignment #2 20 pages including its matching cover. The exact canonical Master v3.1, source lock, questions, core, protocols, original cover and six diagram sources remain unchanged. Earlier publication files and export records remain at their original paths.

The current reader paginator is tracked in the publication assets and pinned by the publication lock. It decodes the actual cloned image nodes before measuring, rather than relying on separate preloads, so native cold loads preserve the approved allocation. The approved preview module remains unchanged as review custody.

`prepare.py` creates the successor static reader assets from the approved editable review. The browser page bodies in `proposal-pages.html` and `assignment-pages.html` are the settled allocation used by both the native reader and PDFs. Never reallocate or regenerate a changed design without its current approval.

After verifying the approved page allocation, reproduce with the bundled Python and cached WeasyPrint 66.0:

```sh
python docs/exports/reference-v3.1-r2/prepare.py
python docs/exports/reference-v3.1-r2/bundle.py
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib UV_OFFLINE=true uv run --no-project --with weasyprint==66.0 python docs/exports/reference-v3.1-r2/render.py
python docs/exports/reference-v3.1-r2/finalize.py
python docs/exports/reference-v3.1-r2/verify.py
```

Use a Python environment containing lxml, Pillow and pypdf for the preparation, bundle, finalization and verification steps. The renderer's isolated environment needs only WeasyPrint and its dependencies. No provider key or private runtime configuration is loaded.

The full submission ZIP contains both PDFs and all explicitly linked source/evidence files at their relative paths. Extract it before opening the PDFs so those links resolve beside the documents. Each tagged PDF also embeds the source-only evidence ZIP. This avoids the previous `file:///api/documentation/...` links, which depended on an invalid filesystem location. The original evidence ZIP is retained byte-for-byte inside the package. Browser HTML uses ES modules; a loopback static server may be required for its optional interactive pagination. The PDFs are readable directly.

The PDF engine does not reproduce the original SVG’s embedded cover fonts and mask faithfully. Each PDF therefore overlays an exact 2172 × 2896 browser rendering of its approved cover, with the original SVG preserved underneath and in the package. `COVER_RENDER.json` records the source and image fingerprints; the verifier checks the embedded image pixels against the approved capture. The six architecture diagrams remain unchanged vector SVGs. This affects export rendering only.

`verify.py` checks every rendered text block against its PDF page, every substantive SVG label, exact diagram/archive custody, resolved package links, tagged structure, embedded attachment bytes and the unchanged Master/core/protocol fingerprints. These are publication/software checks, not independent sourcing results, completed MoVA acceptance, a new study, supplier authority or faculty acceptance.
