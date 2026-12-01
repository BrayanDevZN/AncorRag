"Le o yaml"
from src.schema import SchemaYaml
from .envs import Envs
import yaml
import os

DEFAULT_PATH = "rag.yaml"


class Settings:

    def __init__(self, path: str | None, env_file: str | None) -> None:

        self.path = path if path is not None else DEFAULT_PATH
        self.env_file = env_file
        self._read_()
        self._env_()
        self._validate_()

    #Le o arquivo
    def _read_(self) -> None:

        if not os.path.exists(self.path):
            raise FileNotFoundError(f"not found {self.path}")

        with open(self.path, encoding="utf-8") as file:

            self.data = yaml.safe_load(file) or {}

    #Carrega os envs (a flag tem prioridade sobre o env_file do yaml)
    #Precisa vir antes da validação, pois o schema resolve os {PLACEHOLDERS}
    def _env_(self) -> None:

        raw = self.data.get("env_file")
        paths = [raw] if isinstance(raw, str) else list(raw or [])

        if self.env_file is not None:
            paths = [self.env_file]

        #Sem nenhum caminho, o Envs procura o .env padrão
        self.envs = [Envs(path=path) for path in paths] or [Envs(path=None)]
        self.env = self.envs[0]

    #Valida o yaml e preenche o que faltou pelo env
    def _validate_(self) -> None:

        self.schema = SchemaYaml.model_validate(self.data)

        database = self.schema.database

        if database.url is None:
            database.url = self.env.get(name="url_db")

        if database.db_key is None:
            database.db_key = self.env.get(name="db_key")
