import asyncio

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import typer

from stanza.config.settings import settings
from stanza.core.orchestrator import StanzaAutonomousAgent

app = typer.Typer(
    name="stanza",
    help="Stanza Agent v3.3 CLI - Intelligent Document & Structural Reasoning Engine for ARA OS 12",
    add_completion=False,
)
console = Console()


def _build_agent() -> StanzaAutonomousAgent:
    try:
        return StanzaAutonomousAgent(db_path=settings.db_path, ledger_path=settings.ledger_path)
    except ValueError as exc:
        # A corrupt ledger file is a hard stop, not a fresh start.
        console.print(f"[bold red]Erro:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def info():
    """Display Stanza Agent v3.3 architecture telemetry and subsystem status."""
    agent = _build_agent()
    integrity = agent.ledger.verify_integrity()

    table = Table(title="Stanza Agent v3.3 Subsystem Matrix (ARA OS 12)", show_header=True, header_style="bold cyan")
    table.add_column("Subsystem", style="bold white")
    table.add_column("Architecture", style="green")
    table.add_column("Status", style="bold yellow")

    table.add_row("Zero-Trust Shield", "Regex Heuristics + Shannon Entropy Inspector", "ACTIVE")
    table.add_row("ARA OS 12 Doc Engine", "Hierarchical Section Parser + Flesch Readability + SHA256", "ACTIVE")
    table.add_row("Linguistic Engine", "Neuro-Symbolic Stanza Segmenter + Python AST Inspector", "ACTIVE")
    table.add_row("Cognitive Memory", "SQLite 3-Tier (BM25 + Cosine Vector + Temporal Decay)", "ACTIVE")
    table.add_row("DAG Orchestrator", "Async Topological Sort + Self-Healing Daemon", "ACTIVE")
    table.add_row(
        "Cryptographic Ledger",
        f"HMAC-SHA256 + Merkle Root ({integrity['total_blocks']} blocks)",
        "VERIFIED" if integrity["valid"] else "CORRUPTED",
    )

    console.print(
        Panel.fit("[bold magenta]STANZA AGENT v3.3 — ARA OS 12 SOVEREIGN EDITION[/bold magenta]", border_style="cyan")
    )
    console.print(table)
    if not integrity["valid"]:
        console.print(f"[bold red]Ledger corrompido:[/bold red] {integrity.get('reason', '')}")
        raise typer.Exit(code=1)


@app.command()
def run(
    prompt: str = typer.Argument(..., help="Mission prompt or document text to process"),
    code: str = typer.Option("", "--code", "-c", help="Optional Python snippet for AST analysis"),
    json_out: bool = typer.Option(False, "--json", help="Output raw JSON telemetry"),
):
    """Execute an autonomous multi-stage DAG mission through Stanza Agent v3.3."""
    agent = _build_agent()
    result = asyncio.run(agent.process_mission(prompt=prompt, code_snippet=code if code else None))

    if json_out:
        console.print_json(data=result)
    elif result["status"] == "SUCCESS":
        console.print(Panel(f"[bold cyan]Status:[/bold cyan] {result['status']}", title="Stanza Mission Verdict"))
        console.print(f"[bold green]Primary Intent:[/bold green] {result['synthesis']['primary_intent']}")
        console.print(f"[bold green]Summary:[/bold green] {result['synthesis']['summary']}")
        console.print(f"[bold green]Document Fingerprint:[/bold green] {result['synthesis']['document_fingerprint']}")
        console.print(f"[bold yellow]Merkle Root:[/bold yellow] {result['cryptographic_proof']['merkle_root']}")
        console.print(f"[bold yellow]Block Hash:[/bold yellow] {result['cryptographic_proof']['block_hash']}")
    else:
        console.print(Panel(f"[bold red]Status:[/bold red] {result['status']}", title="Stanza Mission Verdict"))
        if result["status"] == "BLOCKED_BY_FIREWALL":
            console.print(
                f"[bold red]Blocked Threat Vectors:[/bold red] {result['security_verdict']['detected_vectors']}"
            )
        elif result["status"] == "BLOCKED_BY_AST":
            console.print(f"[bold red]Unsafe code detected:[/bold red] {result['security_warnings']}")
        else:
            console.print(f"[bold red]Error:[/bold red] {result.get('error', 'unknown')}")

    if result["status"] != "SUCCESS":
        # Blocked/failed missions must fail the shell too, so scripts and CI
        # can tell a rejection apart from a verified mission (v3.2 exited 0).
        raise typer.Exit(code=1)


@app.command()
def audit():
    """Verify the cryptographic integrity of the local HMAC-SHA256 & Merkle Audit Ledger."""
    agent = _build_agent()
    report = agent.ledger.verify_integrity()
    console.print_json(data=report)
    if not report["valid"]:
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
