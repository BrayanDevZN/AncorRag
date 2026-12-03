"Junta todos os clientes"
from .category import Category
from .documents import Documents
from .embendings import Embendings
from .files import Files
from .memory import Memory


class AncorClient(Documents, Files, Embendings, Memory, Category):

    def __init__(self, url:str, api_key:str)-> None:

        super().__init__(url=url, api_key=api_key)
