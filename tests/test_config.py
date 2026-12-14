import pytest

from pcagent.config import Config


def test_default_config_is_loopback(monkeypatch):
    monkeypatch.delenv("PCAGENT_BASE_URL", raising=False)
    monkeypatch.delenv("PCAGENT_MODEL", raising=False)
    monkeypatch.delenv("PCAGENT_TIMEOUT", raising=False)
    monkeypatch.delenv("PCAGENT_MAX_TOKENS", raising=False)

    config = Config.from_environment()
    assert config.base_url == "http://127.0.0.1:1234/v1"


def test_remote_host_is_rejected(monkeypatch):
    monkeypatch.setenv("PCAGENT_BASE_URL", "https://example.com/v1")
    with pytest.raises(ValueError, match="Offline mode"):
        Config.from_environment()


def test_localhost_is_allowed(monkeypatch):
    monkeypatch.setenv("PCAGENT_BASE_URL", "http://localhost:1234/v1")
    assert Config.from_environment().base_url == "http://localhost:1234/v1"
