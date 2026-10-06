# Applied NLP evaluation runner

This runner compares a lexical baseline with a transparent concept-normalized semantic proxy and their hybrid. It also compares direct field extraction with extraction that retains an exact supporting passage.

Run from the repository root:

```bash
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py
```

The bundled records are labelled development fixtures and have not been independently reviewed. They verify the experiment code and expose failure modes; they are not final research evidence. An embedding-based semantic retriever and independently reviewed authentic labels remain pending.
