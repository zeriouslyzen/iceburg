import sys
from pathlib import Path
import os
import click

from .protocol import iceberg_protocol
from .config import load_config
from .vectorstore import VectorStore


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("query", type=str)
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), default=None, help="Optional output file to save the report")
@click.option("--fast", is_flag=True, default=False, help="Use smallest available models and skip retrieval for speed")
@click.option("--hybrid", is_flag=True, default=False, help="Use small models for L1-L2 and larger models for L3-L4")
@click.option("--verbose", "-v", is_flag=True, default=False, help="Print intermediate reasoning from each layer")
@click.option("--evidence-strict", is_flag=True, default=False, help="Fail run on evidence/principle framing mismatches or missing citations")
@click.option("--domain", default="", help="Comma-separated domain tags to filter memory (e.g., biophysics,neuroscience)")
@click.option("--no-web", is_flag=True, default=False, help="Disable web-backed literature search in Scrutineer")
@click.option("--pdf-quotes", is_flag=True, default=False, help="Enable PDF snippet extraction for citations (if available)")
def run(query: str, out_path: Path | None, fast: bool, hybrid: bool, verbose: bool, evidence_strict: bool, domain: str, no_web: bool, pdf_quotes: bool) -> None:
    if fast and hybrid:
        click.echo("--fast and --hybrid are mutually exclusive", err=True)
        sys.exit(2)
    # propagate env toggles for tools
    if no_web:
        os.environ["ICEBURG_ENABLE_WEB"] = "0"
    if pdf_quotes:
        os.environ["ICEBURG_ENABLE_PDF"] = "1"
    domains = [d.strip() for d in (domain.split(",") if domain else []) if d.strip()]
    report = iceberg_protocol(query, fast=fast, hybrid=hybrid, verbose=verbose, evidence_strict=evidence_strict, domains=domains)
    click.echo(report)
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report)


@main.command("ingest")
@click.argument("paths", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option("--source", default="corpus", help="Source tag for metadata")
def ingest_cmd(paths: tuple[Path, ...], source: str) -> None:
    cfg = load_config()
    vs = VectorStore(cfg)
    texts: list[str] = []
    metas: list[dict] = []
    for p in paths:
        if p.is_dir():
            for sub in p.rglob("*"):
                if sub.is_file() and sub.suffix.lower() in {".txt", ".md", ".markdown", ".json"}:
                    try:
                        texts.append(sub.read_text(errors="ignore"))
                        metas.append({"path": str(sub), "source": source})
                    except Exception:
                        continue
        else:
            try:
                texts.append(p.read_text(errors="ignore"))
                metas.append({"path": str(p), "source": source})
            except Exception:
                continue
    if texts:
        vs.add(texts, metadatas=metas)
        click.echo(f"Ingested {len(texts)} documents into vector store.")
    else:
        click.echo("No documents ingested.", err=True)
        sys.exit(1)


@main.command("intelligence")
@click.option("--summary", is_flag=True, default=False, help="Show intelligence summary")
@click.option("--clear", is_flag=True, default=False, help="Clear all intelligence data")
@click.option("--training", is_flag=True, default=False, help="Show training data summary")
def intelligence_cmd(summary: bool, clear: bool, training: bool) -> None:
    """View emergence intelligence collected by the system"""
    try:
        from .intelligence_feed import IntelligenceFeed
        from .training_data_generator import TrainingDataGenerator
        
        cfg = load_config()
        intelligence_feed = IntelligenceFeed(cfg.data_dir)
        training_generator = TrainingDataGenerator(cfg.data_dir)
        
        if clear:
            intelligence_feed.clear_intelligence()
            training_generator.clear_training_data()
            click.echo("All intelligence and training data cleared.")
            return
        
        if summary:
            intel_summary = intelligence_feed.get_intelligence_summary()
            click.echo("=== Emergence Intelligence Summary ===")
            click.echo(f"Total Intelligence Collected: {intel_summary.get('total_intelligence', 0)}")
            
            if intel_summary.get('patterns'):
                click.echo("\n=== Patterns Detected ===")
                for pattern_type, count in intel_summary['patterns'].items():
                    if isinstance(count, int):
                        click.echo(f"{pattern_type}: {count}")
                    elif isinstance(count, dict):
                        click.echo(f"{pattern_type}:")
                        for sub_type, sub_count in count.items():
                            click.echo(f"  {sub_type}: {sub_count}")
            
            if intel_summary.get('recent_intelligence'):
                click.echo("\n=== Recent Intelligence ===")
                for intel in intel_summary['recent_intelligence'][-3:]:  # Show last 3
                    click.echo(f"- {intel.get('emergence_type', 'unknown')}: {intel.get('core_principle', '')[:100]}...")
        
        if training:
            training_summary = training_generator.get_training_data_summary()
            click.echo("\n=== Training Data Summary ===")
            for data_type, count in training_summary.items():
                click.echo(f"{data_type}: {count} examples")
        
        if not summary and not training and not clear:
            # Default: show both summaries
            intelligence_cmd(True, False, True)
            
    except ImportError:
        click.echo("Emergence intelligence system not available.", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error accessing intelligence: {e}", err=True)
        sys.exit(1)


@main.command("chat")
@click.argument("query", type=str)
@click.option("--fast", is_flag=True, default=False, help="Use smallest available models for speed")
@click.option("--hybrid", is_flag=True, default=False, help="Use small models for L1 and larger models for L2")
@click.option("--verbose", "-v", is_flag=True, default=False, help="Print intermediate reasoning")
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), default=None, help="Optional output file to save the response")
def chat_cmd(query: str, fast: bool, hybrid: bool, verbose: bool, out_path: Path | None) -> None:
    """Quick research chat mode - bypasses full protocol for fast Q&A"""
    if fast and hybrid:
        click.echo("--fast and --hybrid are mutually exclusive", err=True)
        sys.exit(2)
    
    # Use chat mode in protocol
    response = iceberg_protocol(query, fast=fast, hybrid=hybrid, verbose=verbose, mode="chat")
    click.echo(response)
    
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(response)


@main.command("weave")
@click.argument("principle_id", type=str)
@click.option("--out", "out_path", type=click.Path(dir_okay=False, path_type=Path), default=None, help="Output file for generated code")
@click.option("--verbose", "-v", is_flag=True, default=False, help="Print intermediate reasoning")
def weave_cmd(principle_id: str, out_path: Path | None, verbose: bool) -> None:
    """Generate code from a stored principle"""
    try:
        from .graph_store import KnowledgeGraph
        from .agents import weaver
        from .config import load_config
        
        cfg = load_config()
        kg = KnowledgeGraph(cfg)
        
        # Retrieve the principle
        principle = kg.get_principle(principle_id)
        if not principle:
            click.echo(f"Principle {principle_id} not found.", err=True)
            sys.exit(1)
        
        # Generate code
        if verbose:
            click.echo(f"Generating code for principle: {principle_id}")
        
        generated_code = weaver.run(cfg, principle, verbose=verbose)
        
        # Display or save code
        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(generated_code)
            click.echo(f"Code saved to: {out_path}")
        else:
            click.echo("=== Generated Code ===")
            click.echo(generated_code)
            
    except ImportError:
        click.echo("Weaver agent not available.", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error generating code: {e}", err=True)
        sys.exit(1)
