"Cliente da rota /files"
from typing import Any
from ._base import Base


class Files(Base):

    #Guarda o arquivo bruto no servidor
    #Passe os bytes (content + name) ou o caminho (path)
    def upload(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> Any:

        files = self._file_(name=name, content=content, path=path)

        return self._send(method="POST", path="files/", files=files)

    #Baixa o arquivo (devolve os bytes)
    def download(self, file:str, with_content:bool=False) -> bytes:

        query = {"with_content": "true"} if with_content else None

        return self._send(method="GET", path="files/{file}", params={"file": file}, query=query)

    #Lista os nomes dos arquivos
    def names(self) -> list[str]:

        return self._send(method="GET", path="files/names")

    #Apaga o arquivo
    def delete(self, file:str) -> Any:

        return self._send(method="DELETE", path="files/{file}", params={"file": file})
