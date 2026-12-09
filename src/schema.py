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


class ConfigDbDocs(BaseModel):
    size: int = Field(default=384)
    name: str = Field(default="docs")


class ConfigDbMemory(BaseModel):
    size: int = Field(default=384)
    name: str = Field(default="memory")

class ConfigDbCategory(BaseModel):
    size: int = Field(default=384)
    name: str = Field(default="category")

class Database(BaseModel):

    url: str | None = Field(default=None)
    db_key: str | None = Field(default=None)
    memory: ConfigDbMemory = Field(default_factory=ConfigDbMemory)
    docs: ConfigDbDocs = Field(default_factory=ConfigDbDocs)
    category: ConfigDbCategory = Field(default_factory=ConfigDbCategory)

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

class Model(BaseModel):
    embendings: str = Field(default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    reranking: str | None = Field(default=None)

class Agent(BaseModel):
    agent_api_key: str|None = Field(default=None, validate_default=True)
    base_url: str|None = Field(default=None, validate_default=True)
    max_tokens: int = Field(default=400)
    model_name: str = Field(default="Qwen/Qwen2.5-3B-Instruct")

    #Usa o valor do yaml ("{NOME}" vira a variável NOME). Se vazio, lê a variável agent_api_key
    @field_validator("agent_api_key", mode="before")
    @classmethod
    def read_api_key(cls, value):
        value = resolve_env(value)
        return value if value is not None else os.getenv("agent_api_key")

    #Idem, com a variável agent_base_url
    @field_validator("base_url", mode="before")
    @classmethod
    def read_base_url(cls, value):
        value = resolve_env(value)
        return value if value is not None else os.getenv("agent_base_url")

class Cache(BaseModel):
    expires:int = Field(default=60)

class SchemaYaml(BaseModel):

    env_file: list[str] = Field(default_factory=list)
    database: Database
    chunking: Chunking = Field(default_factory=Chunking)
    search: Search = Field(default_factory=Search)
    config: Config
    model: Model = Field(default_factory=Model)
    agent: Agent = Field(default_factory=Agent)
    cache: Cache = Field(default_factory=Cache)

    #Aceita "env_file: .env" ou uma lista de arquivos
    @field_validator("env_file", mode="before")
    @classmethod
    def env_file_to_list(cls, value):
        if value is None:
            return []
        return [value] if isinstance(value, str) else value