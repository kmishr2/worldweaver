from app.llm import generate_ollama_answer
from app.schemas import Citation


class FakeOllamaResponse:
    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict[str, str]:
        return {"response": "Mira Valen is the heir to the Moon Throne."}


def test_generate_ollama_answer_calls_local_model(monkeypatch) -> None:
    captured_payload = {}

    def fake_post(url, json, timeout):
        captured_payload["url"] = url
        captured_payload["json"] = json
        captured_payload["timeout"] = timeout
        return FakeOllamaResponse()

    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.1")
    monkeypatch.setattr("app.llm.httpx.post", fake_post)

    answer = generate_ollama_answer(
        question="Who is heir to the moon throne?",
        citations=[
            Citation(
                chunk_id=1,
                lore_entry_id=1,
                lore_entry_title="Mira Valen",
                lore_entry_type="character",
                text="Mira Valen is heir to the Moon Throne.",
                score=0.87,
            )
        ],
    )

    assert answer is not None
    assert answer.text == "Mira Valen is the heir to the Moon Throne."
    assert answer.model == "llama3.1"
    assert answer.provider == "ollama"
    assert captured_payload["url"] == "http://127.0.0.1:11434/api/generate"
    assert captured_payload["json"]["model"] == "llama3.1"
    assert "Who is heir to the moon throne?" in captured_payload["json"]["prompt"]
    assert "Mira Valen is heir" in captured_payload["json"]["prompt"]
    assert captured_payload["json"]["stream"] is False
    assert captured_payload["timeout"] == 60.0
