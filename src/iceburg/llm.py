from typing import List, Optional, Dict, Any
import os
import time
from datetime import datetime
from pathlib import Path
import ollama


def _log_prompt_event(record: Dict[str, Any]) -> None:
    try:
        data_dir = Path(os.getenv("ICEBURG_DATA_DIR", "./data")).expanduser().resolve()
        log_dir = data_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "prompts.jsonl"
        # Avoid orjson to minimize deps coupling here
        import json as _json
        with log_file.open("a", encoding="utf-8") as f:
            f.write(_json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass


def chat_complete(model: str, prompt: str, system: Optional[str] = None, temperature: float = 0.2, options: Optional[Dict[str, Any]] = None, context_tag: Optional[str] = None) -> str:
    messages: List[Dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    merged_opts: Dict[str, Any] = {"temperature": temperature}
    if options:
        merged_opts.update(options)
        if "temperature" not in options:
            merged_opts["temperature"] = temperature

    ts_start = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    t0 = time.time()
    try:
        print(f"[TIME] {context_tag or 'LLM'} start {ts_start} model={model}")
    except Exception:
        pass

    response: Dict[str, Any] = ollama.chat(
        model=model,
        messages=messages,
        options=merged_opts,
    )
    content = response["message"]["content"]

    t1 = time.time()
    ts_end = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    duration_ms = int((t1 - t0) * 1000)

    # Log JSONL record
    _log_prompt_event({
        "ts_start": ts_start,
        "ts_end": ts_end,
        "duration_ms": duration_ms,
        "model": model,
        "context": context_tag or "",
        "options": merged_opts,
        "input": {
            "system": (system or "")[:2000],
            "prompt": prompt[:4000],
        },
        "output": {
            "text": content[:8000],
        },
    })

    try:
        print(f"[TIME] {context_tag or 'LLM'} end {ts_end} duration={duration_ms}ms")
    except Exception:
        pass

    return content


def embed_texts(model: str, texts: List[str]) -> List[List[float]]:
    embeddings: List[List[float]] = []
    for text in texts:
        result = ollama.embeddings(model=model, prompt=text)
        embeddings.append(result["embedding"])  # type: ignore[index]
    return embeddings
