import pytest
from fastapi.testclient import TestClient

from src.api.app import create_app
from src.ingestion.access import allowed_labels
from src.pipeline import Answer
from src.vectordb.base import ACCESS_LABEL, DOC_ID, SECTION, TEXT, TITLE, SearchHit


def make_hit() -> SearchHit:
    return SearchHit(
        chunk_id="IK-003#000",
        score=0.87,
        payload={
            DOC_ID: "IK-003",
            TITLE: "Yıllık İzin Politikası",
            SECTION: "İzin hakkı",
            ACCESS_LABEL: "tum_calisanlar",
            TEXT: "Çalışanlar 16 iş günü yıllık izin kullanabilir.",
        },
    )


class FakeService:
    def __init__(self, chunks: int = 192) -> None:
        self._chunks = chunks
        self.calls: list[tuple[str, object]] = []

    def chunks(self) -> int:
        return self._chunks

    def stats(self) -> dict:
        return {
            "collection": "test_collection",
            "provider": "memory",
            "embedding_model": "fake",
            "llm_model": "fake",
            "chunks": self._chunks,
        }

    def ask(self, question: str, scope) -> Answer:
        self.calls.append((question, scope))
        return Answer(
            answer="16 iş günü [1].",
            sources=(make_hit(),),
            allowed_labels=allowed_labels(scope),
        )


@pytest.fixture()
def service() -> FakeService:
    return FakeService()


@pytest.fixture()
def client(service: FakeService) -> TestClient:
    return TestClient(create_app(service_factory=lambda: service))


def test_index_page_is_served(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Şirket İçi" in response.text
    assert "text/html" in response.headers["content-type"]


def test_health_reports_collection(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["chunks"] == 192
    assert body["collection"] == "test_collection"


def test_access_labels_are_listed(client: TestClient) -> None:
    body = client.get("/access-labels").json()

    assert "ik" in body["departments"]
    assert "ik_gizli" in body["labels"]
    assert "tum_calisanlar" in body["labels"]


def test_ask_returns_answer_and_sources(client: TestClient, service: FakeService) -> None:
    response = client.post(
        "/ask",
        json={"question": "Yıllık izin kaç gün?", "department": "ik"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answer"].startswith("16 iş günü")
    assert body["sources"][0]["doc_id"] == "IK-003"
    assert body["sources"][0]["access_label"] == "tum_calisanlar"
    assert set(body["allowed_labels"]) == {"tum_calisanlar", "ik"}
    assert service.calls[0][1].department == "ik"


def test_extra_labels_reach_the_scope(client: TestClient, service: FakeService) -> None:
    response = client.post(
        "/ask",
        json={
            "question": "Ücret bandı nedir?",
            "department": "ik",
            "extra_labels": ["ik_gizli"],
        },
    )

    assert response.status_code == 200
    assert "ik_gizli" in response.json()["allowed_labels"]
    assert "ik_gizli" in service.calls[0][1].extra_labels


def test_unknown_department_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/ask",
        json={"question": "soru", "department": "pazarlama"},
    )

    assert response.status_code == 400
    assert "unknown department" in response.json()["detail"]


def test_unknown_extra_label_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/ask",
        json={"question": "soru", "department": "ik", "extra_labels": ["herkes"]},
    )

    assert response.status_code == 400


def test_blank_question_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/ask",
        json={"question": "   ", "department": "ik"},
    )

    assert response.status_code == 422


def test_empty_index_returns_actionable_error() -> None:
    app = create_app(service_factory=lambda: FakeService(chunks=0))
    response = TestClient(app).post(
        "/ask",
        json={"question": "soru", "department": "ik"},
    )

    assert response.status_code == 409
    assert "python main.py index" in response.json()["detail"]
