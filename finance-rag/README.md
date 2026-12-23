# Finance document search (RAG)

Ask a question about finance PDFs and get an answer with the document, page and text it came from.
When the answer is not in the documents, the app says so. Everything runs on your machine.

## Run

```bash
ollama pull llama3.2
ollama pull nomic-embed-text
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python fetch_samples.py
.venv/bin/uvicorn --factory app.server:create_app --port 8765
```

- Main page: http://127.0.0.1:8765/ (ask, see the source, browse the document tree, add a PDF)
- Testing page: http://127.0.0.1:8765/testing (questions with known answers)
- Fast tests without models: `.venv/bin/python -m pytest`
- Score with real models: `.venv/bin/python evaluate.py`

## How it works

| Step | File | What happens |
|---|---|---|
| Read | `app/ingest.py` | PDF into a tree: document, page, chunk. Table rows rebuilt from word positions |
| Label | `app/tables.py` | Each table row gets year and type on every value |
| Search | `app/retrieve.py` | Keyword (BM25) and meaning (embeddings), best pages first, rows asked by name first |
| Answer | `app/graph.py` | LangGraph: retrieve, answer, check, retry once, refuse |
| Serve | `app/server.py` | FastAPI and two HTML pages |

LangChain gives the model, embedding and message interfaces. LangGraph runs the flow.

The check is code, not the model: every number in the answer must be in a retrieved source, and a value
from another year is rejected.

## Measured (llama3.2 and nomic-embed-text)

| Version | 20 building questions | 10 held-out questions |
|---|---|---|
| First version | 13/20 | 4/10 |
| With labelled table rows and name lookup | 18/20 | 9/10 |

A third set of 10 questions, written after the last change: **8/10**.
Overall 35/40, with the right value among the sources for 34 of 34 answerable questions.

**5 wrong answers were shown as correct.** Most come from taking a number from another row or another
document that defines the term differently. The check cannot catch this. A person must read the source.

The held-out questions were seen while fixing, so only the third set is a clean measure, and it is small.

## Limits

- English only. Hindi text in these PDFs comes out garbled and is removed.
- No OCR: scanned PDFs give no text. See `llm-agent-engineer/08-document-extraction`.
- Table labelling needs a clear header of years and Actuals/Budget/Revised.
- Vectors are kept in memory and cached on disk. A large set needs a vector database.
- No login. Run it on your own machine only.
- No calculation. It only finds values.

## Sources of the sample documents

Union Budget 2026-27, Ministry of Finance, Government of India. Downloaded by `fetch_samples.py`
and not copied into this repository.

| Document | Link |
|---|---|
| Budget at a Glance | https://www.indiabudget.gov.in/doc/Budget_at_Glance/budget_at_a_glance.pdf |
| Budget Speech | https://www.indiabudget.gov.in/doc/Budget_Speech.pdf |
| Annual Financial Statement | https://www.indiabudget.gov.in/doc/AFS/allafs.pdf |

The site shows the latest budget at these links, so figures will change after the next one.
