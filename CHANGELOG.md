# Changelog — Stanza Agent

## 3.3.0 — 2026-12-10

Super update medido sobre a v3.2.0 (parada desde 2026-11-07).

### Segurança — corrigido por medição

- **AST cego para chamadas por atributo (AST-002):** `subprocess.Popen(...)`,
  `pickle.loads(...)`, `yaml.load(...)` e `marshal.loads(...)` passavam sem
  nenhum aviso. A causa: o analisador só comparava o nome da função sem
  resolver o caminho pontilhado — e `Popen` nem estava no conjunto (só
  `popen`, minúsculo). Agora resolve nomes pontilhados (`os.system`,
  `subprocess.Popen`, `pickle.loads`, `yaml.load`...), e `subprocess.*` só
  conta com `shell=True` (sem ele é o jeito seguro de rodar comandos).
- **Escape de sandbox invisível:** `().__class__.__bases__[0].__subclasses__()`
  não gerava nenhum aviso. Atributos dunder (`__class__`, `__bases__`,
  `__subclasses__`, `__globals__`, `__builtins__`...) agora são reportados
  como `sandbox_escapes`.
- **Código perigoso voltava como SUCCESS:** uma missão com `eval(user_input)`
  terminava `SUCCESS` com `ast_valid=True` e os avisos enterrados no payload.
  Agora missões com avisos de AST voltam `BLOCKED_BY_AST` (HTTP 403 na API,
  exit 1 na CLI) e o evento é registrado no ledger.
- **Shield furado:** `rm -rf /` sozinho e `wget ... | sh` não eram detectados
  (o padrão exigia `;` antes do `rm` e só conhecia `| bash`). Padrões
  generalizados para `rm -rf`, `| sh`/`| bash` com `curl`/`wget`.
- **Base64 nunca detectável:** o detector de entropia usa limite 6.2, mas o
  alfabeto base64 tem entropia máxima log2(64) = 6.0 — um blob base64 nunca
  disparava nada. Novo vetor `BASE64_OBFUSCATION` para tokens longos do
  alfabeto base64 (hashes hexadecimais não contam).
- **Chave HMAC padrão embutida no código:** qualquer pessoa podia forjar
  assinaturas do ledger com a chave publicada no repositório. Agora a chave
  vem de `STANZA_HMAC_SECRET`; sem ela, uma chave local aleatória é gerada
  uma vez e guardada em `.stanza_hmac.key` (0600, ignorado pelo git), com
  aviso no stderr.

### Integridade do ledger — corrigido por medição

- **Arquivo de ledger corrompido virava cadeia nova "válida":** um JSON
  inválido era descartado em silêncio e o agente criava um bloco gênese,
  com `verify_integrity()` retornando `valid=True` e 1 bloco — a trilha de
  auditoria sumia e ninguém percebia. Agora o carregamento falha em voz
  alta (`ValueError` com mensagem clara) e a CLI sai com erro.
- **O payload não era guardado nos blocos:** só o `payload_hash` existia, então
  não havia como provar o que foi registrado. Os blocos agora guardam o
  payload e a verificação recalcula o hash dele.
- **A raiz Merkle nunca era recalculada:** `verify_integrity()` agora
  reconstrói a árvore a partir dos hashes guardados e compara com a raiz
  do último bloco.

### Robustez — corrigido por medição

- **Caminho de DB/ledger inválido derrubava o agente** com traceback cru
  (`OperationalError`/`FileNotFoundError`). O diretório pai é criado quando
  possível; se não der, cai para SQLite em memória (volátil) com aviso.
- **Nó curado quebrava a missão:** se um estágio do DAG falhasse e o
  "curador" devolvesse o dicionário padrão, a síntese fazia
  `parse_data['primary_intent']` e a missão morria com `KeyError`. A síntese
  e o registro do ledger agora usam `.get()` com defaults, e uma falha do
  DAG volta `MISSION_FAILED` em vez de exceção.
- **Missão bloqueada saía com exit 0:** `stanza run` com prompt bloqueado
  (ou código perigoso) terminava como sucesso no shell. Agora sai com
  exit 1; `stanza audit` com ledger corrompido também.
- **Settings mortas:** `max_dag_concurrency` e `max_healing_retries` existiam
  no `settings.py` e nunca eram lidos. Agora limitam o paralelismo por
  camada do DAG (semáforo) e os retries dos nós. `STANZA_LOG_LEVEL` no
  docker-compose não tinha código que o lesse (removido); o compose agora
  persiste o ledger no volume (`STANZA_LEDGER_PATH=/app/data/...`).

### Limpeza

- Dependências mortas removidas: `httpx`, `networkx` e `pyyaml` não tinham
  nenhum import em `src/` (verificado por grep). `httpx` foi para as
  dependências de desenvolvimento (é usado pelo `TestClient` nos testes) e
  `bandit` entrou no dev também.
- `ruff format` aplicado em `src/` e `tests/`; o CI agora verifica a
  formatação.
- Novo `.env.example` só com variáveis que o código realmente lê.

### Testes

- De 7 para 30 testes: segurança do AST e do Shield, bloqueio por AST,
  integridade do ledger (corrupção, payload, Merkle), fallback de caminhos,
  regressão do `KeyError`, API (health, mission, bloqueio 403, document,
  memory, audit) e CLI (info, run, bloqueios com exit 1).

## 3.2.0 — 2026-11-07

- Resolve Ruff/AST test syntax, harden Python 3.12 CI matrix & add ARA OS 12 Document Engine.

## 3.0.0 — 2026-11-03

- Upgrade para Sovereign DAG, Hybrid Memory & Cryptographic Ledger.
