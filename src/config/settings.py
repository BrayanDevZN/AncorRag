"Le o yaml"
from .schema import SchemaYaml
from .envs import Envs
import yaml
import os
class Settings:

    def __init__(self, path:str="rag.yaml")-> None:

        self.path = path
        self._read_()
        self._env_()

    #Le o arquivo e o valida
    def _read_(self) -> None:

        if not os.path.exists(self.path):
            raise FileNotFoundError(f"not found {self.path}")

        with open(self.path, encoding="utf-8") as file:

            data = yaml.safe_load(file)

        self.config = SchemaYaml.model_validate(data)

    

    #Preenche as variaveis pelo env
    def _env_(self) -> None:

        if self.config.database.env_file is not None:

            instance = Envs(path=self.config.database.env_file)
            api_key = self.config.database.api_key
            self.config.database.api_key = api_key if api_key is not None else instance.get(name="api_key")
            url_db = self.config.database.url
            self.config.database.url = url_db if url_db is not None else instance.get(name="url_db")
            db_key = self.config.database.db_key
            self.config.database.db_key = db_key if db_key is not None else instance.get(name="db_key")

    


    

    
            

        
        