"Cliente da rota /documents"
import requests
from ._base import Base


class Documents(Base):

    #Envia o arquivo para ser lido, dividido e salvo no banco
    #Passe os bytes (content + name) ou o caminho (path)
    def add(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> requests.Response:

        files = self._file_(name=name, content=content, path=path)

        return self._send(method="POST", path="documents/", files=files)

    #Salva no banco um arquivo que já está no servidor (em /files)
    def add_from_storage(self, filename:str) -> requests.Response:

        return self._send(method="POST", path="documents/file/{filename}", params={"filename": filename})

    #Busca por similaridade, pode filtrar por arquivo e página
    def query(self, question:str, file:str|None=None, page:int|None=None) -> requests.Response:

        return self._send(method="GET", path="documents/", body=question,
                          query={"file": file, "page": page})
