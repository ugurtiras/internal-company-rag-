"""FastAPI layer and the single-page chat UI."""

from collections.abc import Callable
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.api.service import RagService
from src.ingestion.access import (
    ALLOWED_ACCESS_LABELS,
    DEPARTMENT_LABELS,
    AccessScope,
    InvalidScopeError,
)
from src.llm.base import LLMError
from src.retrieval.retriever import EmptyQueryError

STATIC_DIR = Path(__file__).parent / "static"


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    department: str = Field(min_length=1, max_length=50)
    user_id: str = Field(default="demo-user", max_length=100)
    extra_labels: list[str] = Field(default_factory=list)


class SourceItem(BaseModel):
    chunk_id: str
    doc_id: str
    title: str
    section: str
    score: float
    access_label: str
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    allowed_labels: list[str]


class HealthResponse(BaseModel):
    collection: str
    provider: str
    embedding_model: str
    llm_model: str
    chunks: int


def create_app(service_factory: Callable[[], RagService] | None = None) -> FastAPI:
    """Build the app. Tests inject a fake service through service_factory."""
    factory = service_factory or RagService.from_config
    cache: dict[str, RagService] = {}

    def get_service() -> RagService:
        if "service" not in cache:
            cache["service"] = factory()
        return cache["service"]

    app = FastAPI(
        title="Internal Company RAG",
        description="Role-aware document assistant. Access is enforced per department.",
        version="0.1.0",
    )

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(**get_service().stats())

    @app.get("/access-labels")
    def access_labels() -> dict:
        return {
            "departments": sorted(DEPARTMENT_LABELS),
            "labels": sorted(ALLOWED_ACCESS_LABELS),
        }

    @app.post("/ask", response_model=AskResponse)
    def ask(request: AskRequest) -> AskResponse:
        question = request.question.strip()
        if not question:
            raise HTTPException(status_code=422, detail="Soru boş olamaz.")

        service = get_service()
        if service.chunks() == 0:
            raise HTTPException(
                status_code=409,
                detail="Indeks boş. Önce 'python main.py index' çalıştırın.",
            )

        try:
            scope = AccessScope(
                user_id=request.user_id.strip() or "demo-user",
                department=request.department,
                extra_labels=frozenset(request.extra_labels),
            )
            result = service.ask(question, scope)
        except InvalidScopeError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except EmptyQueryError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except LLMError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        return AskResponse(
            answer=result.answer,
            allowed_labels=sorted(result.allowed_labels),
            sources=[
                SourceItem(
                    chunk_id=hit.chunk_id,
                    doc_id=hit.payload.get("doc_id", ""),
                    title=hit.payload.get("title", ""),
                    section=hit.payload.get("section", ""),
                    score=round(hit.score, 4),
                    access_label=hit.access_label,
                    text=hit.payload.get("text", ""),
                )
                for hit in result.sources
            ],
        )

    return app


app = create_app()
