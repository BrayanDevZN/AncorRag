"Cliente da rota /files"
import requests
from ._base import Base


class Files(Base):

    #Guarda o arquivo bruto no servidor
    #Passe os bytes (content + name) ou o caminho (path)
    def upload(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> requests.Response:

        files = self._file_(name=name, content=content, path=path)

        return self._send(method="POST", path="files/", files=files)

    #Baixa o arquivo
    def download(self, file:str, with_content:bool=False) -> requests.Response:

        query = {"with_content": "true"} if with_content else None

        return self._send(method="GET", path="files/{file}", params={"file": file}, query=query)

    #Lista os nomes dos arquivos
    def names(self) -> requests.Response:

        return self._send(method="GET", path="files/names")

    #Apaga o arquivo
    def delete(self, file:str) -> requests.Response:

        return self._send(method="DELETE", path="files/{file}", params={"file": file})
