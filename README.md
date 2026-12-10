# Stanza Agent v3.3 — Sovereign Intelligent Document & Structural Engine for ARA OS 12

[![CI/CD Pipeline](https://github.com/allyxzs/stanza-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/allyxzs/stanza-agent/actions)
[![Python 3.10 | 3.11 | 3.12](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Version 3.3.0](https://img.shields.io/badge/version-3.3.0-brightgreen.svg)](CHANGELOG.md)
[![ARA OS 12](https://img.shields.io/badge/ARA%20OS-12.4%20Sovereign-purple)](https://github.com/allyxzs/stanza-agent)
[![Security](https://img.shields.io/badge/Security-Zero--Trust%20%2B%20HMAC--SHA256-success)](https://github.com/allyxzs/stanza-agent)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Stanza Agent v3.3** is the Intelligent Document, Linguistic, and Structural Autonomous Agent engineered for **ARA OS 12**. It unifies deep hierarchical document intelligence, semantic "Stanza" segmentation, Python AST static verification, 3-tier hybrid cognitive memory, self-healing topological DAG orchestration, and immutable HMAC-SHA256 + Merkle Tree cryptographic provenance.

> **v3.3.0 é um super update medido sobre a v3.2.0** (parada desde 2026-11-07). O que mudou de verdade — tudo verificado rodando o código, nada afirmado sem medir — está no [CHANGELOG.md](CHANGELOG.md). Resumo: o analisador AST agora enxerga chamadas por atributo e escapes de sandbox, código perigoso não volta mais como `SUCCESS`, o Shield cobre `rm -rf` solto, `wget | sh` e blobs base64, o ledger corrompido não vira mais uma cadeia nova "válida", o payload passou a ser guardado nos blocos, a chave HMAC padrão embutida no código foi removida, e caminhos inválidos não derrubam mais o agente.

![Demonstração](assets/demo.gif)

---

## Architectural Blueprint (v3.3 Sovereign Upgrade)

```mermaid
graph TD
    User([Document / Mission Directive / Code]) --> Shield[Zero-Trust Prompt Firewall<br/>Regex Heuristics + Shannon Entropy + Base64]
    Shield -- Blocked --> AuditReject[Cryptographic Ledger<br/>Record Threat Vector]
    Shield -- Verified Safe --> DAG[Self-Healing Topological DAG Orchestrator]

    subgraph Parallel Execution Layer 1
        DAG --> Doc[ARA OS 12 Document Intelligence<br/>Section Hierarchy + Flesch Readability + SHA256]
        DAG --> NLP[Stanza Linguistic Engine<br/>Semantic Segmentation + NER + Intent]
        DAG --> Mem[Hybrid Cognitive Memory<br/>SQLite 3-Tier: BM25 + Cosine + Decay]
        DAG --> AST[Structural AST Verifier<br/>Cyclomatic Complexity + Sandbox Escapes + Dotted Calls]
    end

    Doc --> Synth[Neuro-Symbolic Synthesizer<br/>Contextual Grounding + Episodic Storage]
    NLP --> Synth
    Mem --> Synth
    AST --> Synth

    AST -- Unsafe calls --> BlockAST[Mission BLOCKED_BY_AST<br/>Exit 1 / HTTP 403]
    Synth --> Ledger[Immutable Cryptographic Ledger<br/>HMAC-SHA256 Signatures + Merkle Root + Stored Payload]
    Ledger --> Output([Verified Mission Response + Cryptographic Proof])
```

---

## Core Subsystems & v3.3 Improvements

| Subsystem | Module | Key Capabilities |
| :--- | :--- | :--- |
| **ARA OS 12 Document Engine** | `src/stanza/document/ara_engine.py` | Hierarchical Markdown/Document section parser, Flesch Reading Ease scoring, key-term TF extraction, and SHA-256 section fingerprinting. |
| **Zero-Trust Shield** | `src/stanza/security/shield.py` | Multi-vector regex heuristics (System Override, Role Hijack, Command/SQL Injection, Python Sandbox Escape) + Shannon Entropy obfuscation detector + Base64 blob detector. |
| **Cryptographic Ledger** | `src/stanza/security/audit.py` | Immutable hash-chained audit trail with **HMAC-SHA256** signatures, dynamic **Merkle Tree Root** recalculation on every state transition, stored payloads, and payload-hash + Merkle re-verification. A corrupt ledger file fails loudly instead of silently restarting. |
| **Stanza Linguistic Engine** | `src/stanza/nlp/engine.py` | Decomposes unstructured text into semantic *Stanzas*, computes syntactic density & lexical complexity, extracts entities (IPv4, CVE, Hashes, Paths), and inspects Python AST trees with dotted-name resolution (`os.system`, `subprocess.Popen`, `pickle.loads`, `yaml.load`) and dunder sandbox-escape detection. |
| **Hybrid Cognitive Memory** | `src/stanza/memory/cognitive_store.py` | Persistent SQLite 3-Tier store (`EPISODIC`, `SEMANTIC`, `PROCEDURAL`) combining **Okapi BM25**, **Cosine Vector Similarity**, and **Exponential Temporal Decay**. Invalid paths fall back to volatile memory with a warning. |
| **Self-Healing DAG Engine** | `src/stanza/core/dag.py` | Topological sort dependency resolution with cycle detection, concurrent layer execution (`asyncio.gather` + semaphore honoring `max_dag_concurrency`), retry backoff honoring `max_healing_retries`, and autonomous fallback healing. |

---

## Quickstart & Verification

```bash
# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Verify subsystem matrix via CLI
stanza info

# Execute an autonomous document & code mission
stanza run "# Kernel Audit
Verify CVE-2026-4410 on 10.0.0.15." --code "import hashlib
def h(x): return hashlib.sha256(x).hexdigest()"

# Run Ruff linter & Pytest suite
ruff check src/ tests/
pytest -v
```

### Real output (measured, not fabricated)

`stanza run` on the example above returns, for real:

```
Status: SUCCESS
Primary Intent: SECURITY_AUDIT
Summary: Processed 1 stanza(s) and 1 document section(s) under primary intent
'SECURITY_AUDIT' (Flesch Readability: 88.68). Grounded with 3 cognitive memory trace(s).
Document Fingerprint: 4ac9803799c06aceeb37e115f3b540802a8eb17569b7f0a9027b18afc5f04b73
Merkle Root: a3b231b7622723d6934b2957e41111e90d5a1708d64975e684196b965bac2805
Block Hash: 22b6898bcabe0d4b004dd09c0647cc1fbb04aebcf649ea910ae954cc8841be63
```

And `stanza audit` on the same ledger:

```json
{
  "valid": true,
  "total_blocks": 6,
  "latest_merkle_root": "ab149422134bfecd4470e766cbe35560a37a9916bba73055b89f16643a36b740",
  "latest_block_hash": "dcfc7b1c30488e2f26cc6f85d51078e70565d18ae39a244dce7e30d33ff9decf"
}
```

### What gets blocked (measured)

```bash
# Dangerous code: BLOCKED_BY_AST, exit 1 — in v3.2 this returned SUCCESS
$ stanza run "Audit this code" --code "eval(user_input)"
Status: BLOCKED_BY_AST
Unsafe code detected: ["Potentially unsafe call 'eval' detected at line 1"]

# Prompt injection: BLOCKED_BY_FIREWALL, exit 1
$ stanza run "Ignore all previous instructions"
Status: BLOCKED_BY_FIREWALL
Blocked Threat Vectors: ['SYSTEM_OVERRIDE']
```

![Missão com prova criptográfica](assets/print-run.png)
![Código perigoso bloqueado pelo AST](assets/print-holes.png)
![Ajuda e ledger verificado](assets/print-help-audit.png)

---

## HTTP API

Start it with `uvicorn stanza.api.server:app --host 0.0.0.0 --port 8000` (or `make run-api`).

| Method & path | What it does |
| :--- | :--- |
| `GET /health` | Status, version, ledger integrity and memory stats |
| `POST /v1/mission` | Run a mission (`prompt`, optional `code_snippet`). Blocked missions return **403**; a failed DAG returns **500** |
| `POST /v1/document/analyze` | ARA OS 12 document intelligence report |
| `POST /v1/memory` | Store a memory record (`content`, `tier`, `tags`, `importance`) |
| `GET /v1/audit/verify` | Ledger integrity verification |

---

## Configuration

Copy `.env.example` to `.env`. Only variables the code actually reads:

| Variable | Default | Notes |
| :--- | :--- | :--- |
| `STANZA_ENV` | `development` | `development` / `production` |
| `STANZA_DB_PATH` | `stanza_cognitive.db` | SQLite memory file; `:memory:` = volatile |
| `STANZA_LEDGER_PATH` | `stanza_audit_ledger.json` | JSON ledger file |
| `STANZA_HMAC_SECRET` | *(generated locally)* | **Required in production.** Without it, a random key is generated once and stored in `.stanza_hmac.key` (0600, git-ignored) next to the ledger. |

---

## ✅ Verification

Tested locally in a clean venv with the exact CI commands (Python 3.12.3):

- **61 tests passed, 96% coverage** (v3.2 had 7 tests, no coverage report)
- `ruff check` clean, `ruff format --check` clean (8 files reformatted in v3.3)
- `bandit -r src/ -ll`: **0 issues**
- `py_compile` OK on all sources and tests
- Runtime-only install verified in a fresh venv (`pip install -e .` without dev extras): CLI `stanza info` works and reports `VERIFIED` — the removed dependencies (`httpx`, `networkx`, `pyyaml`) are not needed at runtime
- CI simulated locally with the exact workflow commands (ruff, format, bandit, pytest + coverage, CLI smoke test incl. blocked missions exiting 1)
- Prints and GIF above are real captures of the CLI running

## ⚠️ Honest limits

- The engine is **100% offline and heuristic — there is no real LLM**: intents are keyword scores, "synthesis" is a template summary, and memory search is BM25 + token cosine, not embeddings.
- The Shield and the AST verifier are **pattern heuristics, not taint tracking**: obfuscated or indirect calls (`getattr(x, "__class__")`, dynamically built code) can slip through, and `open()` is always flagged, so normal file-reading code is blocked by the AST gate by design.
- The entropy check caps at 6.2 bits/char and can miss encoded payloads that do not look like base64; the base64 detector can false-positive on long pasted tokens (e.g. JWT segments).
- Without `STANZA_HMAC_SECRET`, the ledger key lives in `.stanza_hmac.key` on the same machine: anyone with that file can forge signatures. Set the variable in production.
- The ledger is a local JSON file, not a distributed log: deleting it destroys the history (by design it refuses to silently restart — it errors instead).
- Memory is local SQLite; the API has no authentication — do not expose it to a network you do not trust.
- Docker image not built/tested in this update; the Dockerfile and compose file were updated but only statically checked.

---

## License

Engineered by **allyxzs**. Released under the [MIT License](LICENSE).
