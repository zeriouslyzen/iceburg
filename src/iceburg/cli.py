import sys
from pathlib import Path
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
def run(query: str, out_path: Path | None, fast: bool, hybrid: bool, verbose: bool) -> None:
    if fast and hybrid:
        click.echo("--fast and --hybrid are mutually exclusive", err=True)
        sys.exit(2)
    report = iceberg_protocol(query, fast=fast, hybrid=hybrid, verbose=verbose)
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
