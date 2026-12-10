from dataclasses import asdict, dataclass, field
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict, List, Optional


@dataclass
class AuditBlock:
    index: int
    timestamp: float
    actor: str
    action: str
    payload_hash: str
    previous_hash: str
    merkle_root: str
    signature: str
    block_hash: str
    # The recorded payload itself (v3.3+). Older blocks loaded from disk may
    # not carry it; in that case payload_hash is verified via the HMAC only.
    payload: Optional[Dict[str, Any]] = field(default=None)


class CryptographicLedger:
    """
    Immutable Hash-Chained Audit Ledger with HMAC-SHA256 & Merkle Root Verification.
    Ensures every Stanza Agent reasoning step is cryptographically verifiable.
    """

    GENESIS_HASH = "0" * 64

    def __init__(self, secret_key: str, storage_path: Optional[str] = None):
        self.secret_key = secret_key.encode("utf-8")
        self.storage_path = storage_path
        self.chain: List[AuditBlock] = []
        if self.storage_path and os.path.exists(self.storage_path):
            self._load_chain()
        if not self.chain:
            self._create_genesis_block()

    def _compute_sha256(self, data: str) -> str:
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    def _compute_hmac(self, message: str) -> str:
        return hmac.new(self.secret_key, message.encode("utf-8"), hashlib.sha256).hexdigest()

    def _compute_merkle_root(self, hashes: List[str]) -> str:
        if not hashes:
            return self.GENESIS_HASH
        current_layer = list(hashes)
        while len(current_layer) > 1:
            if len(current_layer) % 2 != 0:
                current_layer.append(current_layer[-1])
            next_layer = []
            for i in range(0, len(current_layer), 2):
                combined = current_layer[i] + current_layer[i + 1]
                next_layer.append(self._compute_sha256(combined))
            current_layer = next_layer
        return current_layer[0]

    def _create_genesis_block(self) -> None:
        self.record_event(
            actor="STANZA_KERNEL",
            action="GENESIS_INITIALIZATION",
            payload={"status": "initialized", "version": "3.3.0", "os": "ARA_OS_12"},
        )

    def record_event(self, actor: str, action: str, payload: Dict[str, Any]) -> AuditBlock:
        index = len(self.chain)
        timestamp = time.time()
        serialized_payload = json.dumps(payload, sort_keys=True, default=str)
        payload_hash = self._compute_sha256(serialized_payload)
        previous_hash = self.chain[-1].block_hash if self.chain else self.GENESIS_HASH

        historical_hashes = [b.payload_hash for b in self.chain] + [payload_hash]
        merkle_root = self._compute_merkle_root(historical_hashes)

        raw_block_string = f"{index}|{timestamp:.6f}|{actor}|{action}|{payload_hash}|{previous_hash}|{merkle_root}"
        signature = self._compute_hmac(raw_block_string)
        block_hash = self._compute_sha256(f"{raw_block_string}|{signature}")

        block = AuditBlock(
            index=index,
            timestamp=timestamp,
            actor=actor,
            action=action,
            payload_hash=payload_hash,
            previous_hash=previous_hash,
            merkle_root=merkle_root,
            signature=signature,
            block_hash=block_hash,
            payload=dict(payload),
        )
        self.chain.append(block)
        self._persist()
        return block

    def verify_integrity(self) -> Dict[str, Any]:
        for i, block in enumerate(self.chain):
            expected_prev = self.GENESIS_HASH if i == 0 else self.chain[i - 1].block_hash
            if block.previous_hash != expected_prev:
                return {
                    "valid": False,
                    "corrupted_index": i,
                    "reason": "Broken previous_hash chain link",
                }

            # v3.3+: the stored payload must hash to the stored payload_hash,
            # otherwise the recorded content was altered after the fact.
            if block.payload is not None:
                serialized = json.dumps(block.payload, sort_keys=True, default=str)
                if self._compute_sha256(serialized) != block.payload_hash:
                    return {
                        "valid": False,
                        "corrupted_index": i,
                        "reason": "Payload content does not match payload_hash",
                    }

            raw_block_string = (
                f"{block.index}|{block.timestamp:.6f}|{block.actor}|{block.action}|"
                f"{block.payload_hash}|{block.previous_hash}|{block.merkle_root}"
            )
            expected_sig = self._compute_hmac(raw_block_string)
            if not hmac.compare_digest(block.signature, expected_sig):
                return {
                    "valid": False,
                    "corrupted_index": i,
                    "reason": "Invalid HMAC signature",
                }

            expected_hash = self._compute_sha256(f"{raw_block_string}|{block.signature}")
            if block.block_hash != expected_hash:
                return {
                    "valid": False,
                    "corrupted_index": i,
                    "reason": "Block hash mismatch",
                }

        # The Merkle root of the last block must match the tree recomputed
        # from every stored payload hash.
        if self.chain:
            expected_root = self._compute_merkle_root([b.payload_hash for b in self.chain])
            if self.chain[-1].merkle_root != expected_root:
                return {
                    "valid": False,
                    "corrupted_index": len(self.chain) - 1,
                    "reason": "Merkle root does not match recomputed tree",
                }

        return {
            "valid": True,
            "total_blocks": len(self.chain),
            "latest_merkle_root": self.chain[-1].merkle_root if self.chain else self.GENESIS_HASH,
            "latest_block_hash": self.chain[-1].block_hash if self.chain else self.GENESIS_HASH,
        }

    def _persist(self) -> None:
        if not self.storage_path:
            return
        try:
            parent = os.path.dirname(self.storage_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump([asdict(b) for b in self.chain], f, indent=2)
        except OSError:
            # Unwritable ledger location: keep the chain in memory and warn
            # once instead of crashing the mission (v3.2 raised
            # FileNotFoundError on the first event).
            if not getattr(self, "_persist_warned", False):
                self._persist_warned = True
                import sys

                print(
                    f"Ledger em '{self.storage_path}' não pode ser gravado: mantendo a cadeia só em memória (volátil).",
                    file=sys.stderr,
                )
            self.storage_path = None

    def _load_chain(self) -> None:
        if not self.storage_path:
            return
        # A corrupt ledger file must NEVER silently become a fresh, "valid"
        # genesis chain: that would destroy the audit trail and report
        # VERIFIED on an empty history. Fail loudly instead.
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, list):
                raise ValueError("ledger file does not contain a JSON list")
            self.chain = [
                AuditBlock(
                    index=int(item["index"]),
                    timestamp=float(item["timestamp"]),
                    actor=str(item["actor"]),
                    action=str(item["action"]),
                    payload_hash=str(item["payload_hash"]),
                    previous_hash=str(item["previous_hash"]),
                    merkle_root=str(item["merkle_root"]),
                    signature=str(item["signature"]),
                    block_hash=str(item["block_hash"]),
                    payload=item.get("payload"),
                )
                for item in data
            ]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ValueError(
                f"Ledger file '{self.storage_path}' is corrupt or unreadable ({exc}); "
                "refusing to silently start a fresh chain. Restore a backup or delete "
                "the file deliberately if the audit history may be discarded."
            ) from exc
