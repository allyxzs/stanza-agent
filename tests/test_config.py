"""Config: resolução da chave HMAC (env, arquivo local, efêmera)."""

import stat

from stanza.config.settings import _resolve_hmac_secret


def test_env_key_wins(monkeypatch, tmp_path):
    monkeypatch.setenv("STANZA_HMAC_SECRET", "chave-do-ambiente")
    assert _resolve_hmac_secret(str(tmp_path / "ledger.json")) == "chave-do-ambiente"


def test_local_key_file_is_generated_once_and_reused(monkeypatch, tmp_path):
    monkeypatch.delenv("STANZA_HMAC_SECRET", raising=False)
    ledger = str(tmp_path / "ledger.json")
    key1 = _resolve_hmac_secret(ledger)
    assert len(key1) == 64  # token_hex(32)
    key_file = tmp_path / ".stanza_hmac.key"
    assert key_file.exists()
    assert stat.S_IMODE(key_file.stat().st_mode) == 0o600
    key2 = _resolve_hmac_secret(ledger)
    assert key2 == key1


def test_unwritable_location_falls_back_to_ephemeral_key(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("STANZA_HMAC_SECRET", raising=False)
    blocker = tmp_path / "blocker"
    blocker.write_text("not a dir", encoding="utf-8")
    key = _resolve_hmac_secret(str(blocker / "ledger.json"))
    assert len(key) == 64
    assert "efêmera" in capsys.readouterr().err


def test_key_file_env_override(monkeypatch, tmp_path):
    monkeypatch.delenv("STANZA_HMAC_SECRET", raising=False)
    custom = tmp_path / "custom.key"
    monkeypatch.setenv("STANZA_HMAC_KEY_FILE", str(custom))
    key = _resolve_hmac_secret(str(tmp_path / "ledger.json"))
    assert custom.exists()
    assert custom.read_text(encoding="utf-8").strip() == key
    assert not (tmp_path / ".stanza_hmac.key").exists()
