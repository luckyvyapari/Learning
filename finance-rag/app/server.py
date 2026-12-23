"""FastAPI app: main page, testing page and the API behind them."""

import json
import os
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama, OllamaEmbeddings
from pydantic import BaseModel, Field

from app.graph import build_graph, numbers
from app.retrieve import Index

ROOT = Path(__file__).parent.parent
STATIC = Path(__file__).parent / "static"
MAX_UPLOAD = 20 * 1024 * 1024


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def judge(case: dict, result: dict) -> dict:
    """answer: was the reply right. retrieval: was the expected value among the sources."""
    answered = result["status"] == "answered"
    if case["expect"] is None:
        return {"passed": not answered, "retrieved": None}
    wanted = numbers(case["expect"])
    retrieved = any(wanted <= numbers(c.text) for c in result["chunks"])
    return {"passed": answered and wanted <= numbers(result["answer"]), "retrieved": retrieved}


def create_app(model: BaseChatModel | None = None, embeddings: Embeddings | None = None,
               data: Path | None = None) -> FastAPI:
    data = data or ROOT / "data"
    golden = {c["id"]: c for name in ("golden.json", "holdout.json", "fresh.json")
              for c in json.loads((ROOT / "tests" / name).read_text())}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        index = Index(embeddings or OllamaEmbeddings(model=os.getenv("EMBED_MODEL", "nomic-embed-text")), data / "cache")
        for path in sorted((data / "docs").glob("*.pdf")):
            if not path.name.startswith("._"):
                index.add(path)
        chat = model or ChatOllama(model=os.getenv("CHAT_MODEL", "llama3.2"), temperature=0, format="json", num_ctx=8192)
        app.state.index, app.state.graph = index, build_graph(index, chat)
        yield

    app = FastAPI(title="Finance document search", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    def run(request: Request, question: str) -> dict:
        started = time.perf_counter()
        result = request.app.state.graph.invoke({"question": question})
        result["seconds"] = round(time.perf_counter() - started, 1)
        return result

    def public(result: dict) -> dict:
        return {key: result.get(key) for key in ("answer", "status", "reason", "citation", "steps", "seconds")}

    @app.get("/")
    def main_page() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    @app.get("/testing")
    def testing_page() -> FileResponse:
        return FileResponse(STATIC / "testing.html")

    @app.get("/api/documents")
    def documents(request: Request) -> list[dict]:
        sources = {s["file"]: s for s in json.loads((ROOT / "samples" / "sources.json").read_text())}
        return [{**d, "source": sources.get(d["doc"])} for d in request.app.state.index.tree()]

    @app.post("/api/ask")
    def ask(body: Question, request: Request) -> dict:
        return public(run(request, body.question))

    @app.post("/api/upload")
    def upload(file: UploadFile, request: Request) -> dict:
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(file.filename or "").name).lstrip("._")
        content = file.file.read(MAX_UPLOAD + 1)
        if len(content) > MAX_UPLOAD:
            raise HTTPException(413, "File is larger than 20 MB")
        if not name.lower().endswith(".pdf") or not content.startswith(b"%PDF"):
            raise HTTPException(415, "Only PDF files are accepted")
        target = data / "docs" / name
        if target.exists():
            raise HTTPException(409, "A document with this name already exists")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        try:
            chunks = request.app.state.index.add(target)
        except Exception as error:
            target.unlink()
            raise HTTPException(422, "The PDF could not be read") from error
        return {"doc": name, "chunks": chunks, "warning": "" if chunks else "No text found. Scanned PDFs need OCR."}

    @app.get("/api/tests")
    def tests() -> list[dict]:
        return list(golden.values())

    @app.post("/api/tests/{case_id}")
    def run_test(case_id: str, request: Request) -> dict:
        if case_id not in golden:
            raise HTTPException(404, "Unknown test")
        result = run(request, golden[case_id]["question"])
        return {**public(result), **judge(golden[case_id], result)}

    return app
