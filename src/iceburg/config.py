import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv
from .model_select import resolve_models, resolve_models_small, resolve_models_hybrid


load_dotenv()


@dataclass(frozen=True)
class IceburgConfig:
    data_dir: Path
    surveyor_model: str
    dissident_model: str
    synthesist_model: str
    oracle_model: str
    embed_model: str
    enable_code_generation: bool = True
    max_context_length: int = 8192  # Increased context window
    fast: bool = False


def load_config() -> IceburgConfig:
    base_dir = Path(os.getenv("ICEBURG_DATA_DIR", "./data")).expanduser().resolve()
    base_dir.mkdir(parents=True, exist_ok=True)

    preferred_surveyor = os.getenv("ICEBURG_SURVEYOR_MODEL", "llama3.1:8b")
    preferred_dissident = os.getenv("ICEBURG_DISSIDENT_MODEL", "mistral:7b-instruct")
    preferred_synthesist = os.getenv("ICEBURG_SYNTHESIST_MODEL", "llama3:70b-instruct")
    preferred_oracle = os.getenv("ICEBURG_ORACLE_MODEL", "llama3:70b-instruct")
    preferred_embed = os.getenv("ICEBURG_EMBED_MODEL", "nomic-embed-text")
    enable_code_gen = os.getenv("ICEBURG_ENABLE_CODE_GENERATION", "0") == "1"

    surveyor_m, dissident_m, synthesist_m, oracle_m, embed_m = resolve_models(
        preferred_surveyor,
        preferred_dissident,
        preferred_synthesist,
        preferred_oracle,
        preferred_embed,
    )

    return IceburgConfig(
        data_dir=base_dir,
        surveyor_model=surveyor_m,
        dissident_model=dissident_m,
        synthesist_model=synthesist_m,
        oracle_model=oracle_m,
        embed_model=embed_m,
        enable_code_generation=enable_code_gen,
        fast=False,
    )


def load_config_fast() -> IceburgConfig:
    base = load_config()
    s, d, y, o, e = resolve_models_small()
    return IceburgConfig(
        data_dir=base.data_dir,
        surveyor_model=s,
        dissident_model=d,
        synthesist_model=y,
        oracle_model=o,
        embed_model=e,
        enable_code_generation=base.enable_code_generation,
        fast=True,
    )


def load_config_hybrid() -> IceburgConfig:
    base = load_config()
    s, d, y, o, e = resolve_models_hybrid()
    return IceburgConfig(
        data_dir=base.data_dir,
        surveyor_model=s,
        dissident_model=d,
        synthesist_model=y,
        oracle_model=o,
        embed_model=e,
        enable_code_generation=base.enable_code_generation,
        fast=False,
    )
