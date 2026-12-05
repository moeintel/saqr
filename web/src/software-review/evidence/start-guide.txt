SAQR — PROFESSOR SOFTWARE HANDOFF
3 December 2026

1. INSTALL THE EXACT SOURCE PACKAGE
Extract the archive into a new folder. Keep HANDOFF_MANIFEST.json with it.
Install uv, Python >=3.12 with SQLite >=3.51.3 and FTS5. Node is needed for web checks.
From the extracted Saqr/backend directory:

uv sync --all-extras --frozen
uv run saqr-demo --doctor
uv run saqr-demo --workspace "$HOME/Saqr-professor-demo" --port 4314 --resume

The command prints the local URL and preserves the demonstration folder on exit.
Ctrl+C closes the demo. Reusing the same explicit --resume command checks prior owner
exit and native recovery state before reopening this fictional workspace. Existing
private buyer stores are refused. Port 4310 and the normal buyer app are untouched.

2. DEMONSTRATE THE EXISTING BUYER WORKFLOW
The initial case is clearly labelled development replay: 200 ergonomic task chairs.
Inspect the confirmed quantity, delivery and EN 1335 requirements, suppliers, original
source/evidence, revised offers and open conditions. Open Commercial Intelligence,
then the Decision view. Refresh the comparison: the supported fixture offer is
AED 83,200; an unsupported/incomplete offer remains excluded. The buyer decides.
Use fictional readable documents to exercise no-AI offer review; it makes no provider
request. The demo has no external AI or collection and cannot deliver supplier messages.
The visible banner and Model not configured state identify this limitation.

For actual language processing, install/configure the normal authenticated source
application using backend/README.md and docs/runbook.md. A service address/model and
private credential, current exact-source/use/receiver consent and a finite case budget
are required. The source archive includes configuration examples, no credentials or
model weights. No GPU is required for the local web/API demonstration.

3. CHECK SCANNED DOCUMENTS
The document-ocr extra installs the PDFium renderer. Local Tesseract plus English data
is a separate system dependency: follow the official installation link below. Doctor
reports its availability; startup and queries never download OCR/model artifacts.
Image-only English PDF pages are processed locally with word positions and confidence.
Limits: twenty OCR pages, twelve million pixels per page, eighty million pixels per
file and a sixty-second OCR budget. Limits fail explicitly, without partial acceptance.
Confidence is not proof of correct text. Before its money is used, include the OCR
source in the case input manifest and complete the existing original-document/text
review for every selected segment. Case/source changes invalidate that review.
Mixed image/text layouts, handwriting and arbitrary scans are not independently
qualified. An unreadable page needs a readable source; no guessed price or currency.

4. READ THE UPDATED PROPOSAL PACKAGE AND EVIDENCE
Read docs/reference/fall-2026-software-status-2026-12-03/index.html together with the
preserved v0.10 proposal. The successor records F47/F48/F50, offer/reply review, finite
buyer-mandated conversations/negotiation, optional controlled SMTP/IMAP, reviewed flat
JSON/CSV benchmarks and exact comparable historical analysis. The original architecture,
research methods, seven annexes and PDF/readers stay exact.
Software tests, the fictional demo and developer source checks do not establish
independent human-labelled accuracy, real buying benefit or completed research.
See ACCURACY_REVIEW.json and the unchanged evaluations/nlp/protocol.json.

VERIFICATION
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
uv run python ../docs/journey-map/build.py --check

GPU deployment and real supplier delivery remain excluded from this demonstration
and verification. The implemented conversation/negotiation loop was checked separately
with fictional native cases, replay Model Service and sandbox/injected transports.
To exercise it in the normal authenticated app, follow the finite mandate, account,
source/use and AI processing controls in docs/runbook.md. A real mail service and real
benchmark feeds have not been qualified; tests establish no supplier outcome or saving.
Do not include .env, private stores, credentials or mailbox contents in a submission.
