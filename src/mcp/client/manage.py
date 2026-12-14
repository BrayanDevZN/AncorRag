"Junta todos os clientes do mcp"
from .category import Category
from .documents import Documents
from .embendings import Embendings
from .files import Files
from .memory import Memory


class AncorMcpClient(Documents, Files, Embendings, Memory, Category):

    def __init__(self, url:str, api_key:str)-> None:

        super().__init__(url=url, api_key=api_key)
