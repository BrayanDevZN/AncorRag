from pathlib import Path 
import os 
from dotenv import load_dotenv

class Settings:

    def __init__(self, path:str|None=None)->None:

        self.path = path 
        self.BASE_DIR = Path(__file__).resolve().parent
        self._get_dir_()
        self._load_()
        self._get_envs()

    #Pega o caminho do env 
    def _get_dir_(self) ->None:

        if self.path is not None:

            if not os.path.exists(self.path):
                raise FileNotFoundError(f"Not found {self.path}")

            self.env_file = self.path


        else:

            self.env_file = self.BASE_DIR / ".env"

    def _load_(self) ->None:

        load_dotenv(self.env_file) if os.path.exists(self.env_file) else load_dotenv()


    #Pega as variaveis
    def _get_envs(self) -> None:

        NAMES = ["URL_DB", "ORIGIN", "API_KEY", "RATE_LIMIT", "GLOBAL_RATE_LIMIT", "MODEL"]

        self.envs = {name: os.getenv(name) for name in NAMES}

        


    

    


        