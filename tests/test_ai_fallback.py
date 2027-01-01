import logging
from types import SimpleNamespace

import pygame

from src.engine import ai_handler
from src.engine.taunts import FALLBACK_TAUNTS


def _capture_events(monkeypatch):
    posted_events = []
    monkeypatch.setattr(pygame.event, "post", posted_events.append)
    return posted_events


def test_missing_api_key_uses_fallback_without_creating_a_client(monkeypatch):
    posted_events = _capture_events(monkeypatch)

    def fail_if_called(**_kwargs):
        raise AssertionError("Network client created without an API key")

    monkeypatch.setattr(ai_handler, "API_KEY", None)
    monkeypatch.setattr(ai_handler, "OpenAI", fail_if_called)

    ai_handler.fetch_completion("prompt", phase=2)

    assert posted_events[-1].reply in FALLBACK_TAUNTS[2]


def test_missing_openai_package_uses_fallback(monkeypatch):
    posted_events = _capture_events(monkeypatch)
    monkeypatch.setattr(ai_handler, "API_KEY", "secret-value")
    monkeypatch.setattr(ai_handler, "OpenAI", None)

    ai_handler.fetch_completion("prompt", phase=1)

    assert posted_events[-1].reply in FALLBACK_TAUNTS[1]


def test_request_error_uses_fallback_and_redacts_error(caplog, monkeypatch):
    posted_events = _capture_events(monkeypatch)

    def fail_with_secret(**_kwargs):
        raise RuntimeError("request failed with secret-value")

    monkeypatch.setattr(ai_handler, "API_KEY", "secret-value")
    monkeypatch.setattr(ai_handler, "OpenAI", fail_with_secret)

    with caplog.at_level(logging.WARNING, logger=ai_handler.__name__):
        ai_handler.fetch_completion("prompt", phase=3)

    assert posted_events[-1].reply in FALLBACK_TAUNTS[3]
    assert "secret-value" not in caplog.text


def test_successful_reply_is_posted_and_client_has_a_timeout(monkeypatch):
    posted_events = _capture_events(monkeypatch)
    client_options = {}

    class FakeClient:
        def __init__(self, **kwargs):
            client_options.update(kwargs)
            message = SimpleNamespace(content="  Bow before me.  ")
            completion = SimpleNamespace(choices=[SimpleNamespace(message=message)])
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=lambda **_kw: completion)
            )

    monkeypatch.setattr(ai_handler, "API_KEY", "secret-value")
    monkeypatch.setattr(ai_handler, "OpenAI", FakeClient)

    ai_handler.fetch_completion("prompt", phase=1)

    assert posted_events[-1].reply == "Bow before me."
    assert client_options["timeout"] == ai_handler.AI_TIMEOUT_SECONDS
    assert client_options["max_retries"] == 0


def test_empty_reply_uses_fallback(monkeypatch):
    posted_events = _capture_events(monkeypatch)

    class EmptyClient:
        def __init__(self, **_kwargs):
            message = SimpleNamespace(content="   ")
            completion = SimpleNamespace(choices=[SimpleNamespace(message=message)])
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(create=lambda **_kw: completion)
            )

    monkeypatch.setattr(ai_handler, "API_KEY", "secret-value")
    monkeypatch.setattr(ai_handler, "OpenAI", EmptyClient)

    ai_handler.fetch_completion("prompt", phase=2)

    assert posted_events[-1].reply in FALLBACK_TAUNTS[2]
