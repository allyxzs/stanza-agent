"""Isolamento dos testes: chave HMAC de teste e caminhos temporários.

Precisa rodar ANTES de qualquer import de `stanza`, porque `settings` é
instanciado no import e, sem STANZA_HMAC_SECRET, criaria um arquivo de
chave local no diretório de trabalho.
"""

import os
import tempfile

os.environ.setdefault("STANZA_HMAC_SECRET", "test-secret-for-ci-only")
_TMP = tempfile.mkdtemp(prefix="stanza-tests-")
os.environ.setdefault("STANZA_DB_PATH", ":memory:")
os.environ.setdefault("STANZA_LEDGER_PATH", os.path.join(_TMP, "test_ledger.json"))
