# Manzoor rubric previews · 3 November 2026

These are separate editable review artifacts derived from Master v3.0. They do not replace the canonical Master, active AI Project reader, approved Assignment PDF or any operating permission.

Open `index.html` for the before/after, all scoring criteria, the earlier eleven-section brief, the core-preservation crosswalk and links to both drafts. `proposal.html` has fourteen planned reading pages; `assignment.html` has eighteen with the six original SVGs. Reading divisions are not certified PDF pagination. Pages grow rather than hiding overflow.

## Edit

Use **Edit text → Save edits** in either preview. Edits stay in browser storage, scoped to the document revision. Only changed text blocks are restored; untouched citation links retain their markup. **Restore draft** returns to the supplied review text. **Download HTML** saves a source-editable copy whose assets remain linked to the local preview.

The authoring files are `proposal-content.html`, `assignment-content.html`, `index.html`, `review.css` and `edit.js`. Generate the two reading views with:

```sh
python3 docs/design/manzoor-rubric-previews/build.py
python3 docs/design/manzoor-rubric-previews/build.py --check
```

No PDF or submission ZIP is generated. The current design needs approval before that workflow resumes. Browser-local changes must be reviewed and applied to authoring sources before a final build/export.

## Verify

Use a Python environment with `lxml` for the document checks. The bundled Codex runtime provides it.

```sh
python docs/design/manzoor-rubric-previews/verify.py
node --check docs/design/manzoor-rubric-previews/edit.js
git diff --check
```

The two focused experiments can be repeated using a compatible locked Saqr environment, without loading any private `.env`:

```sh
python docs/design/manzoor-rubric-previews/run_validations.py \
  --python /path/to/compatible/environment/bin/python
```

The six tests use disposable fixtures, injected providers and the existing network-blocking test fixture. They do not open the private instance, process the SOW, invoke a real model or use GPUs. Current logs/JUnit and environment/source hashes live in `evidence/current/`; original 2 November evidence remains in `evidence/original/`.

## Source and approval boundaries

`SOURCE.json` pins canonical Master/lock, NLP protocol, role contract, brand/style authority and existing Assignment assets. The entire tracked predecessor tree is unchanged. The proposal workbook and Assignment architecture brief are exact copies; the older proposal brief retains its different weighting and eleven requirements. Faculty precedence/structure acceptance is unconfirmed, so both sets of proposal requirements are mapped.

The existing Assignment MoVA variance is retained explicitly. Master K2 scope/research questions, the 40 episodes/240 main runs, eighty second-scored outputs, independent NLP protocol, cost ceilings and Phase 2 boundaries remain authoritative. Document coverage does not establish independent quality or completed deployment.

Serve only on loopback for local review. From repository root:

```sh
python3 -m http.server 4387 --bind 127.0.0.1
```

Open `/docs/design/manzoor-rubric-previews/index.html`. The private application on port 4363 is untouched. Later adoption into main/app navigation or PDF publication is outside this preview-only checkpoint.
