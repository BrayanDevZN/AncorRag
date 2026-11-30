from pathlib import Path 
import os 
from dotenv import load_dotenv

class Envs:

    def __init__(self, path:str|None=None)->None:

        self.path = path 
        self.BASE_DIR = Path(__file__).resolve().parent
        self._get_dir_()
        self._load_()
      
    #Pega o caminho do env 
    def _get_dir_(self) ->None:
            if self.path is not None:

                if not os.path.exists(self.path):
                    raise FileNotFoundError(f"Not found {self.path}")

            self.env_file = self.path


        
    def _load_(self) ->None:

        load_dotenv(self.env_file) if os.path.exists(self.env_file) else load_dotenv()


    #Le uma variavel de ambiente
    def get(self, name:str) -> str|None:

        return os.getenv(name)


    

    

    


        