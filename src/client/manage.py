"Junta todos os clientes"
from .documents import Documents
from .files import Files


class AncorClient(Documents, Files):

    def __init__(self, url:str, api_key:str)-> None:

        super().__init__(url=url, api_key=api_key)
