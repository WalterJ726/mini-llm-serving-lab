from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthcheck() -> None:
    assert client.get("/healthz").json() == {"status": "ok"}


def test_non_streaming_completion() -> None:
    response = client.post(
        "/v1/chat/completions",
        json={
            "model": "mock-1",
            "messages": [{"role": "user", "content": "hello"}],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["message"] == {
        "role": "assistant",
        "content": (
            "temperature: 1.0, max_tokens: None, message: hello"
        ),
    }
    assert body["usage"]["total_tokens"] == 7


def test_completion_applies_stop_sequence() -> None:
    response = client.post(
        "/v1/chat/completions",
        json={
            "model": "mock-1",
            "messages": [{"role": "user", "content": "hello"}],
            "stop": "message:",
        },
    )

    assert response.status_code == 200
    content = response.json()["choices"][0]["message"]["content"]
    assert content == "temperature: 1.0, max_tokens: None, "


def test_completion_ignores_stop_sequence_that_is_not_present() -> None:
    response = client.post(
        "/v1/chat/completions",
        json={
            "model": "mock-1",
            "messages": [{"role": "user", "content": "hello"}],
            "stop": "NOT_PRESENT",
        },
    )

    assert response.status_code == 200
    content = response.json()["choices"][0]["message"]["content"]
    assert content.endswith("message: hello")


def test_streaming_completion_uses_sse() -> None:
    with client.stream(
        "POST",
        "/v1/chat/completions",
        json={
            "model": "mock-1",
            "messages": [{"role": "user", "content": "hello"}],
            "stream": True,
        },
    ) as response:
        content = "".join(response.iter_text())

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert '"object":"chat.completion.chunk"' in content
    assert content.endswith("data: [DONE]\n\n")


def test_invalid_request_uses_openai_error_shape() -> None:
    response = client.post(
        "/v1/chat/completions",
        json={"model": "mock-1", "messages": [], "temperature": 3},
    )

    assert response.status_code == 400
    assert response.json()["error"]["type"] == "invalid_request_error"
