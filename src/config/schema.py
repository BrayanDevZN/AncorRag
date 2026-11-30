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
    collection_name: str | None = Field(default=None)
    db_key: str | None = Field(default=None)
    env_file: str | None = Field(default=None)
    api_key: str

    @field_validator("url", "api_key", mode="before")
    @classmethod
    def resolve_placeholders(cls, value):
        return resolve_env(value)


class Chunking(BaseModel):
    size: int
    overlap: int


class Search(BaseModel):

    limit: int
    score: float
    field: Literal["and", "or"] = Field(default="and")


class Config(BaseModel):
    rate_limit: int = Field(default=500)
    global_rate_limit: int = Field(default=10000)


class SchemaYaml(BaseModel):

    database: Database
    chunking: Chunking | None = Field(default=None)
    search: Search | None = Field(default=None)
    model: str | None = Field(default=None)