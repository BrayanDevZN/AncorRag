"Cliente das tools de files"
import base64
from typing import Any
from ._base import Base


class Files(Base):

    #Guarda o arquivo bruto no servidor
    #Passe os bytes (content + name) ou o caminho (path)
    def upload(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> Any:

        name, content = self._file_(name=name, content=content, path=path)

        return self._call_(tool="upload_file", arguments={
            "filename": name, "content": self._encode_(content), "is_base64": True})

    #Baixa o arquivo (devolve os bytes)
    #with_content existe só para ter a mesma assinatura do cliente http, a tool sempre devolve o conteúdo
    def download(self, file:str, with_content:bool=False) -> bytes:

        data = self._call_(tool="download_file", arguments={"file": file})

        if data["is_base64"]:
            return base64.b64decode(data["content"])

        return data["content"].encode("utf-8")

    #Lista os nomes dos arquivos
    def names(self) -> list[str]:

        return self._call_(tool="file_names")

    #Apaga o arquivo
    def delete(self, file:str) -> Any:

        return self._call_(tool="delete_file", arguments={"file": file})
