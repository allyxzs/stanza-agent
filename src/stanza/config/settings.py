import os
import secrets
import stat
import sys

from pydantic import BaseModel, Field

LOCAL_KEY_FILENAME = ".stanza_hmac.key"


def _resolve_hmac_secret(ledger_path: str) -> str:
    """Resolve the HMAC secret key.

    Production: set STANZA_HMAC_SECRET. Without it, a random local key is
    generated once and stored next to the ledger file (0600) so the ledger
    stays verifiable across runs on this machine — but the key is NOT
    committed to the repository and NOT shared between machines.
    """
    env_key = os.getenv("STANZA_HMAC_SECRET")
    if env_key:
        return env_key

    key_file = os.getenv("STANZA_HMAC_KEY_FILE")
    if not key_file:
        parent = os.path.dirname(ledger_path) or "."
        key_file = os.path.join(parent, LOCAL_KEY_FILENAME)
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    key = secrets.token_hex(32)
    try:
        parent = os.path.dirname(key_file)
        if parent:
            os.makedirs(parent, exist_ok=True)
        fd = os.open(key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(key)
        os.chmod(key_file, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        # Unwritable location: ephemeral key for this process only. The
        # ledger written now will not verify in a later process.
        print(
            "STANZA_HMAC_SECRET não definido e não foi possível gravar a chave "
            f"local em '{key_file}': usando chave efêmera (o ledger desta "
            "execução não será verificável depois). Defina STANZA_HMAC_SECRET.",
            file=sys.stderr,
        )
        return key
    print(
        "STANZA_HMAC_SECRET não definido: gerada chave HMAC local em "
        f"'{key_file}' (só nesta máquina). Para produção, defina "
        "STANZA_HMAC_SECRET.",
        file=sys.stderr,
    )
    return key


class StanzaSettings(BaseModel):
    app_name: str = "Stanza Agent v3.3 (ARA OS 12)"
    version: str = "3.3.0"
    ara_os_kernel_version: str = "ARA-OS-12.4-SOVEREIGN"
    environment: str = Field(default_factory=lambda: os.getenv("STANZA_ENV", "development"))
    db_path: str = Field(default_factory=lambda: os.getenv("STANZA_DB_PATH", "stanza_cognitive.db"))
    ledger_path: str = Field(default_factory=lambda: os.getenv("STANZA_LEDGER_PATH", "stanza_audit_ledger.json"))
    max_dag_concurrency: int = 8
    max_healing_retries: int = 3
    zero_trust_strict_mode: bool = True
    hmac_secret_key: str = Field(
        default_factory=lambda: _resolve_hmac_secret(os.getenv("STANZA_LEDGER_PATH", "stanza_audit_ledger.json"))
    )
    bm25_k1: float = 1.5
    bm25_b: float = 0.75


settings = StanzaSettings()
