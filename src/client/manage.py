"Junta todos os clientes"
from .documents import Documents
from .embendings import Embendings
from .files import Files


class AncorClient(Documents, Files, Embendings):

    def __init__(self, url:str, api_key:str)-> None:

        super().__init__(url=url, api_key=api_key)
