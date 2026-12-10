"""Ledger: corrupção não pode virar cadeia nova 'válida'; payload e Merkle."""

import hashlib
import hmac
import json

import pytest

from stanza.security.audit import CryptographicLedger


def test_corrupt_ledger_file_raises_instead_of_resetting(tmp_path):
    bad = tmp_path / "ledger.json"
    bad.write_text("{ this is not json at all", encoding="utf-8")
    with pytest.raises(ValueError, match="corrupt"):
        CryptographicLedger(secret_key="k", storage_path=str(bad))


def test_non_list_ledger_file_raises(tmp_path):
    bad = tmp_path / "ledger.json"
    bad.write_text('{"not": "a list"}', encoding="utf-8")
    with pytest.raises(ValueError, match="corrupt"):
        CryptographicLedger(secret_key="k", storage_path=str(bad))


def test_payload_is_stored_and_survives_reload(tmp_path):
    path = str(tmp_path / "ledger.json")
    ledger = CryptographicLedger(secret_key="k", storage_path=path)
    ledger.record_event("AGENT", "STEP", {"data": 42, "note": "hello"})
    reloaded = CryptographicLedger(secret_key="k", storage_path=path)
    assert reloaded.verify_integrity()["valid"] is True
    assert reloaded.chain[-1].payload == {"data": 42, "note": "hello"}


def test_tampered_payload_content_is_detected(tmp_path):
    path = str(tmp_path / "ledger.json")
    ledger = CryptographicLedger(secret_key="k", storage_path=path)
    ledger.record_event("AGENT", "STEP", {"data": 1})
    ledger.chain[1].payload = {"data": 999}
    result = ledger.verify_integrity()
    assert result["valid"] is False
    assert "payload_hash" in result["reason"]


def test_tampered_merkle_root_is_detected(tmp_path):
    path = str(tmp_path / "ledger.json")
    ledger = CryptographicLedger(secret_key="k", storage_path=path)
    ledger.record_event("AGENT", "STEP", {"data": 1})
    block = ledger.chain[-1]
    block.merkle_root = "0" * 64
    # Re-sign the tampered block so only the Merkle recompute can catch it.
    raw = (
        f"{block.index}|{block.timestamp:.6f}|{block.actor}|{block.action}|"
        f"{block.payload_hash}|{block.previous_hash}|{block.merkle_root}"
    )
    block.signature = hmac.new(b"k", raw.encode(), hashlib.sha256).hexdigest()
    block.block_hash = hashlib.sha256(f"{raw}|{block.signature}".encode()).hexdigest()
    result = ledger.verify_integrity()
    assert result["valid"] is False
    assert "Merkle" in result["reason"]


def test_old_format_blocks_without_payload_still_load(tmp_path):
    path = tmp_path / "ledger.json"
    ledger = CryptographicLedger(secret_key="k", storage_path=str(path))
    ledger.record_event("AGENT", "STEP", {"data": 1})
    data = json.loads(path.read_text(encoding="utf-8"))
    for item in data:
        item.pop("payload", None)
    path.write_text(json.dumps(data), encoding="utf-8")
    reloaded = CryptographicLedger(secret_key="k", storage_path=str(path))
    assert reloaded.verify_integrity()["valid"] is True


def test_unwritable_ledger_path_falls_back_to_memory(tmp_path, capsys):
    blocker = tmp_path / "blocker"
    blocker.write_text("not a dir", encoding="utf-8")
    ledger = CryptographicLedger(secret_key="k", storage_path=str(blocker / "ledger.json"))
    ledger.record_event("AGENT", "STEP", {"data": 1})
    assert ledger.verify_integrity()["valid"] is True
    assert "não pode ser gravado" in capsys.readouterr().err
