# Fictional R6 Scholar quotation assets

All five quotations are synthetic inputs for the Fall 2026 Saqr workflow. The
paired UTF-8 transcriptions preserve the exact commercial and requirement
passages used for native buyer review. The fixture test checks the PNG and text
hashes and uses the transcriptions as recorded supplier replies.

| Quote | Image | Expected case result |
|---|---|---|
| Cedar 1 | [PNG](assets/cedar-01.png) | AED 145,950.00, eligible |
| Falcon 1 | [PNG](assets/falcon-01.png) | AED 152,250.00, eligible |
| Falcon 2 | [PNG](assets/falcon-02.png) | AED 169,050.00, exceeds the buyer cap after review |
| Dune 1 | [PNG](assets/dune-01.png) | Freight and SDK unconfirmed, total unknown |
| Amber 1 | [PNG](assets/amber-01.png) | AED 134,400.00, fails Jazzy SDK requirement |

The [fixture test](../../integration/test_r6_quote_assets.py) exercises a
two-offer Decision Ready result, a HOLD while Falcon's new reply is pending,
and a HOLD after review leaves one offer within the cap. It verifies native
Pass, Fail and Unknown outcomes and checks that neither the model ledger nor
outbox receives new entries.

Use [quotes.json](quotes.json) as the editable source. To regenerate, run
`render.py` with a fresh output directory and local Arial and Arial Bold font
paths via `--regular` and `--bold`. The renderer writes the five PNGs,
transcriptions and SHA-256 manifest.
