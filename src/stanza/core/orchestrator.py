from dataclasses import asdict
from typing import Any, Dict, List, Optional

from stanza.config.settings import settings
from stanza.core.dag import DAGTaskNode, SelfHealingDAGOrchestrator
from stanza.document.ara_engine import ARADocumentIntelligenceEngine
from stanza.memory.cognitive_store import HybridCognitiveMemory
from stanza.nlp.engine import StanzaLinguisticEngine
from stanza.security.audit import CryptographicLedger
from stanza.security.shield import PromptFirewall


class StanzaAutonomousAgent:
    """
    Master Stanza v3.3 Multi-Agent Coordinator for ARA OS 12.
    Unifies Zero-Trust Security, Linguistic Stanza Segmentation, ARA OS 12 Document Intelligence,
    Hybrid Cognitive Memory, Self-Healing DAG Execution, and Cryptographic Provenance Auditing.
    """

    def __init__(
        self,
        db_path: Optional[str] = None,
        ledger_path: Optional[str] = None,
        strict_security: bool = True,
    ):
        self.firewall = PromptFirewall(strict_mode=strict_security)
        self.ledger = CryptographicLedger(
            secret_key=settings.hmac_secret_key,
            storage_path=ledger_path,
        )
        self.nlp = StanzaLinguisticEngine()
        self.doc_engine = ARADocumentIntelligenceEngine(ara_os_version=settings.ara_os_kernel_version)
        self.memory = HybridCognitiveMemory(db_path=db_path or ":memory:")
        self._seed_procedural_knowledge()

    def _seed_procedural_knowledge(self) -> None:
        if self.memory.stats()["total_records"] == 0:
            self.memory.store(
                content="Stanza Protocol v3.3 (ARA OS 12): Decompose documents and prompts into semantic stanzas before DAG synthesis.",
                tier="PROCEDURAL",
                tags=["protocol", "stanza", "dag", "ara-os-12"],
                importance=0.95,
            )
            self.memory.store(
                content="Zero-Trust Directive: All code synthesis outputs must pass Python AST structural and security inspection.",
                tier="PROCEDURAL",
                tags=["security", "ast", "verification"],
                importance=0.98,
            )
            self.memory.store(
                content="Audit Mandate: Every reasoning pipeline stage must be signed with HMAC-SHA256 and chained into the Merkle Ledger.",
                tier="SEMANTIC",
                tags=["cryptography", "merkle", "audit"],
                importance=0.92,
            )

    async def _default_healer(self, node_id: str, exc: Exception, context: Dict[str, Any]) -> Dict[str, Any]:
        self.ledger.record_event(
            actor="SELF_HEALING_DAEMON",
            action=f"RECOVER_NODE_{node_id}",
            payload={"error": str(exc)},
        )
        return {"healed": True, "recovered_node": node_id, "fallback_reason": str(exc)}

    def _audit_integrity_safe(self) -> Dict[str, Any]:
        try:
            return self.ledger.verify_integrity()
        except Exception as exc:  # noqa: BLE001 - integrity must never crash a mission
            return {"valid": False, "reason": f"ledger verification failed: {exc}"}

    async def process_mission(self, prompt: str, code_snippet: Optional[str] = None) -> Dict[str, Any]:
        # 1. Pre-Flight Zero-Trust Security Gate
        verdict = self.firewall.inspect(prompt)
        self.ledger.record_event(
            actor="ZERO_TRUST_SHIELD",
            action="INSPECT_PROMPT",
            payload={
                "is_safe": verdict.is_safe,
                "threat_score": verdict.threat_score,
                "vectors": verdict.detected_vectors,
            },
        )

        if not verdict.is_safe:
            return {
                "status": "BLOCKED_BY_FIREWALL",
                "security_verdict": asdict(verdict),
                "audit_integrity": self.ledger.verify_integrity(),
            }

        # 2. Build Multi-Stage DAG Pipeline
        dag = SelfHealingDAGOrchestrator(
            fallback_healer=self._default_healer,
            max_concurrency=settings.max_dag_concurrency,
        )

        async def node_linguistic_parse(ctx: Dict[str, Any]) -> Dict[str, Any]:
            stanzas = self.nlp.segment_into_stanzas(ctx["raw_prompt"])
            primary_intent = stanzas[0].intent_category if stanzas else "GENERAL_REASONING"
            return {
                "stanza_count": len(stanzas),
                "primary_intent": primary_intent,
                "stanzas": [asdict(s) for s in stanzas],
            }

        async def node_document_intelligence(ctx: Dict[str, Any]) -> Dict[str, Any]:
            report = self.doc_engine.analyze_document(ctx["raw_prompt"])
            return asdict(report)

        async def node_memory_retrieval(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
            recalled = self.memory.retrieve(ctx["raw_prompt"], top_k=3)
            return [asdict(r) for r in recalled]

        async def node_ast_verification(ctx: Dict[str, Any]) -> Dict[str, Any]:
            snippet = ctx.get("code_snippet")
            if not snippet:
                return {"inspected": False, "status": "NO_CODE_PROVIDED"}
            analysis = self.nlp.analyze_python_ast(snippet)
            return asdict(analysis)

        async def node_cognitive_synthesis(ctx: Dict[str, Any]) -> Dict[str, Any]:
            # Healed nodes return {"healed": True, ...} without the expected
            # keys, so every access here must tolerate missing data instead
            # of raising KeyError and crashing the mission (v3.2 bug).
            parse_data = ctx.get("linguistic_stanza_parser") or {}
            doc_data = ctx.get("ara_document_intelligence") or {}
            memories = ctx.get("cognitive_memory_retriever") or []
            ast_data = ctx.get("structural_ast_verifier") or {}

            primary_intent = parse_data.get("primary_intent", "GENERAL_REASONING")
            mem_id = self.memory.store(
                content=f"Mission executed with intent {primary_intent}: {ctx['raw_prompt'][:120]}",
                tier="EPISODIC",
                tags=[primary_intent.lower(), "mission", "ara-os-12"],
                importance=0.80,
            )

            sections = doc_data.get("sections", [])
            synthesis_summary = (
                f"Processed {parse_data.get('stanza_count', 0)} stanza(s) and {len(sections)} document section(s) "
                f"under primary intent '{primary_intent}' (Flesch Readability: {doc_data.get('flesch_reading_ease')}). "
                f"Grounded with {len(memories)} cognitive memory trace(s)."
            )
            ast_warnings = list(ast_data.get("security_warnings", [])) + list(ast_data.get("sandbox_escapes", []))
            return {
                "summary": synthesis_summary,
                "episodic_memory_id": mem_id,
                "primary_intent": primary_intent,
                "document_fingerprint": doc_data.get("document_fingerprint", ""),
                "ara_os_version": doc_data.get("ara_os_version", settings.ara_os_kernel_version),
                "ast_valid": bool(ast_data.get("is_valid_python", True)) and not ast_warnings,
            }

        dag.add_node(
            DAGTaskNode(
                "linguistic_stanza_parser",
                "Segment prompt into semantic stanzas",
                node_linguistic_parse,
                max_retries=settings.max_healing_retries,
            )
        )
        dag.add_node(
            DAGTaskNode(
                "ara_document_intelligence",
                "Analyze document structure & readability for ARA OS 12",
                node_document_intelligence,
                max_retries=settings.max_healing_retries,
            )
        )
        dag.add_node(
            DAGTaskNode(
                "cognitive_memory_retriever",
                "Retrieve hybrid BM25+Vector memories",
                node_memory_retrieval,
                max_retries=settings.max_healing_retries,
            )
        )
        dag.add_node(
            DAGTaskNode(
                "structural_ast_verifier",
                "Inspect code AST structure & safety",
                node_ast_verification,
                max_retries=settings.max_healing_retries,
            )
        )
        dag.add_node(
            DAGTaskNode(
                "neuro_symbolic_synthesizer",
                "Synthesize final verified response",
                node_cognitive_synthesis,
                dependencies=[
                    "linguistic_stanza_parser",
                    "ara_document_intelligence",
                    "cognitive_memory_retriever",
                    "structural_ast_verifier",
                ],
                max_retries=settings.max_healing_retries,
            )
        )

        try:
            dag_output = await dag.execute({"raw_prompt": prompt, "code_snippet": code_snippet})
        except Exception as exc:  # noqa: BLE001 - a failed DAG must report, not crash
            self.ledger.record_event(
                actor="STANZA_ORCHESTRATOR",
                action="MISSION_FAILED",
                payload={"error": str(exc)},
            )
            return {
                "status": "MISSION_FAILED",
                "error": str(exc),
                "audit_integrity": self._audit_integrity_safe(),
            }

        context = dag_output.get("context", {})
        ast_data = context.get("structural_ast_verifier") or {}

        # 2b. AST security gate: code with dangerous calls or sandbox escapes
        # must NOT come back as a verified SUCCESS (v3.2 returned SUCCESS
        # with ast_valid=True and the warnings buried in the payload).
        ast_warnings = list(ast_data.get("security_warnings", [])) + list(ast_data.get("sandbox_escapes", []))
        if ast_warnings:
            self.ledger.record_event(
                actor="AST_VERIFIER",
                action="BLOCK_AST_UNSAFE_CODE",
                payload={"warnings": ast_warnings},
            )
            return {
                "status": "BLOCKED_BY_AST",
                "security_warnings": ast_warnings,
                "ast_analysis": ast_data,
                "audit_integrity": self.ledger.verify_integrity(),
            }

        # 3. Record Cryptographic Provenance Block
        synthesis = context.get("neuro_symbolic_synthesizer") or {}
        latest_block = self.ledger.record_event(
            actor="STANZA_ORCHESTRATOR",
            action="MISSION_COMPLETED",
            payload={
                "intent": synthesis.get("primary_intent", "GENERAL_REASONING"),
                "stanza_count": (context.get("linguistic_stanza_parser") or {}).get("stanza_count", 0),
                "document_fingerprint": synthesis.get("document_fingerprint", ""),
                "telemetry": dag_output.get("telemetry", {}),
            },
        )

        return {
            "status": "SUCCESS",
            "security_verdict": asdict(verdict),
            "linguistic_analysis": context.get("linguistic_stanza_parser", {}),
            "document_intelligence": context.get("ara_document_intelligence", {}),
            "recalled_memories": context.get("cognitive_memory_retriever", []),
            "ast_analysis": ast_data,
            "synthesis": synthesis,
            "dag_telemetry": dag_output.get("telemetry", {}),
            "cryptographic_proof": asdict(latest_block),
            "audit_integrity": self.ledger.verify_integrity(),
        }
