import os
import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

PLACEHOLDER = re.compile(r"^\{(\w+)\}$")


def resolve_env(value):
    """Se o valor for "{NOME}", troca pelo valor da variável de ambiente NOME."""
    if not isinstance(value, str):
        return value
    match = PLACEHOLDER.match(value)
    if not match:
        return value
    name = match.group(1)
    if name not in os.environ:
        raise ValueError(f"variável de ambiente {name} não definida")
    return os.environ[name]


class Database(BaseModel):

    url: str | None = Field(default=None)
    collection_name: str = Field(default="rag_data")
    size: int = Field(default=384)
    db_key: str | None = Field(default=None)
    env_file: str | None = Field(default=None)

    @field_validator("url", mode="before")
    @classmethod
    def resolve_placeholders(cls, value):
        return resolve_env(value)


class Chunking(BaseModel):
    size: int = Field(default=400)
    overlap: int = Field(default=60)


class Search(BaseModel):

    limit: int = Field(default=3)
    score: float = Field(default=0.4)
    field: Literal["and", "or"] = Field(default="and")


class Config(BaseModel):
    api_key: str
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    rate_limit: int = Field(default=100)
    global_rate_limit: int = Field(default=10000)

    @field_validator("api_key", mode="before")
    @classmethod
    def resolve_placeholders(cls, value):
        return resolve_env(value)


class SchemaYaml(BaseModel):

    database: Database
    chunking: Chunking = Field(default_factory=Chunking)
    search: Search = Field(default_factory=Search)
    config: Config
    model: str = Field(default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")