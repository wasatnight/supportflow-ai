import httpx
import pytest
from pytest import MonkeyPatch

from app.services.ollama_service import (
    SAFE_FALLBACK,
    OllamaService,
    OllamaServiceError,
)

OLLAMA_BASE_URL = "http://127.0.0.1:11434"


def create_response(
    payload: dict[str, object],
) -> httpx.Response:
    request = httpx.Request(
        "GET",
        f"{OLLAMA_BASE_URL}/api/tags",
    )

    return httpx.Response(
        status_code=200,
        json=payload,
        request=request,
    )


def test_ollama_is_available_with_required_model(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_get(
        url: str,
        timeout: float,
    ) -> httpx.Response:
        assert url == f"{OLLAMA_BASE_URL}/api/tags"
        assert timeout == 5.0

        return create_response(
            {
                "models": [
                    {
                        "name": "qwen3.5:4b",
                    }
                ]
            }
        )

    monkeypatch.setattr(
        "app.services.ollama_service.httpx.get",
        fake_get,
    )

    service = OllamaService()

    service.ensure_available()


def test_ollama_is_not_available(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_get(
        url: str,
        timeout: float,
    ) -> httpx.Response:
        request = httpx.Request(
            "GET",
            url,
        )

        raise httpx.ConnectError(
            "Connection refused",
            request=request,
        )

    monkeypatch.setattr(
        "app.services.ollama_service.httpx.get",
        fake_get,
    )

    service = OllamaService()

    with pytest.raises(
        OllamaServiceError,
        match="Ollama no está disponible",
    ):
        service.ensure_available()


def test_required_model_is_not_installed(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_get(
        url: str,
        timeout: float,
    ) -> httpx.Response:
        return create_response(
            {
                "models": [
                    {
                        "name": "otro-modelo:latest",
                    }
                ]
            }
        )

    monkeypatch.setattr(
        "app.services.ollama_service.httpx.get",
        fake_get,
    )

    service = OllamaService()

    with pytest.raises(
        OllamaServiceError,
        match=r"qwen3\.5:4b no está instalado",
    ):
        service.ensure_available()


def test_sensitive_identity_request_uses_safe_fallback(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_get(
        url: str,
        timeout: float,
    ) -> httpx.Response:
        return create_response(
            {
                "models": [
                    {
                        "name": "qwen3.5:4b",
                    }
                ]
            }
        )

    def fake_post(
        url: str,
        json: dict[str, object],
        timeout: float,
    ) -> httpx.Response:
        request = httpx.Request(
            "POST",
            url,
        )

        return httpx.Response(
            status_code=200,
            json={
                "message": {
                    "content": (
                        "La solicitud se revisará para verificar "
                        "si los datos corresponden a su identidad "
                        "registrada. Le solicitamos proporcionar "
                        "el documento de identificación oficial."
                    )
                }
            },
            request=request,
        )

    monkeypatch.setattr(
        "app.services.ollama_service.httpx.get",
        fake_get,
    )
    monkeypatch.setattr(
        "app.services.ollama_service.httpx.post",
        fake_post,
    )

    service = OllamaService()

    suggestion = service.generate_reply(
        subject="Mi factura arroja datos que no son míos",
        conversation=["Cliente: Mi factura arroja otros datos que no son míos."],
    )

    assert suggestion == SAFE_FALLBACK


def test_unsupported_follow_up_promise_uses_safe_fallback(
    monkeypatch: MonkeyPatch,
) -> None:
    def fake_get(
        url: str,
        timeout: float,
    ) -> httpx.Response:
        return create_response(
            {
                "models": [
                    {
                        "name": "qwen3.5:4b",
                    }
                ]
            }
        )

    def fake_post(
        url: str,
        json: dict[str, object],
        timeout: float,
    ) -> httpx.Response:
        request = httpx.Request(
            "POST",
            url,
        )

        return httpx.Response(
            status_code=200,
            json={
                "message": {
                    "content": (
                        "Para revisar su factura, necesito que proporcione "
                        "el número de referencia. Una vez recibida esta "
                        "información, se realizará una revisión interna. "
                        "Le mantendré informado sobre el progreso."
                    )
                }
            },
            request=request,
        )

    monkeypatch.setattr(
        "app.services.ollama_service.httpx.get",
        fake_get,
    )
    monkeypatch.setattr(
        "app.services.ollama_service.httpx.post",
        fake_post,
    )

    service = OllamaService()

    suggestion = service.generate_reply(
        subject="Mi factura arroja datos que no son míos",
        conversation=["Cliente: Mi factura arroja otros datos que no son míos."],
    )

    assert suggestion == SAFE_FALLBACK
