from typing import List, Optional, Dict, Any
import ollama


def chat_complete(model: str, prompt: str, system: Optional[str] = None, temperature: float = 0.2, options: Optional[Dict[str, Any]] = None) -> str:
    messages: List[Dict[str, str]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    merged_opts: Dict[str, Any] = {"temperature": temperature}
    if options:
        merged_opts.update(options)
        if "temperature" not in options:
            merged_opts["temperature"] = temperature
    response: Dict[str, Any] = ollama.chat(
        model=model,
        messages=messages,
        options=merged_opts,
    )
    return response["message"]["content"]


def embed_texts(model: str, texts: List[str]) -> List[List[float]]:
    embeddings: List[List[float]] = []
    for text in texts:
        result = ollama.embeddings(model=model, prompt=text)
        embeddings.append(result["embedding"])  # type: ignore[index]
    return embeddings
