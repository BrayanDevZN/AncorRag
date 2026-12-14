"Cliente da rota /documents"
from typing import Any
from ._base import Base


class Documents(Base):

    #Envia o arquivo para ser lido, dividido e salvo no banco
    #Passe os bytes (content + name) ou o caminho (path)
    def add(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> Any:

        files = self._file_(name=name, content=content, path=path)

        return self._send(method="POST", path="documents/", files=files)

    #Salva no banco um arquivo que já está no servidor (em /files)
    def add_from_storage(self, filename:str) -> Any:

        return self._send(method="POST", path="documents/file/{filename}", params={"filename": filename})

    #Pergunta aos documentos: busca os trechos e o agente responde com base neles
    #Devolve {"response": texto, "score": float} ("response" só vem se o agent estiver configurado), ou "not found points" se não achar trechos
    #(a geração do modelo local pode demorar, por isso o timeout maior)
    def query(self, question:str, file:str|None=None, page:int|None=None,
              timeout:int=300) -> Any:

        return self._send(method="GET", path="documents/", body=question,
                          query={"file": file, "page": page}, timeout=timeout)


    #Apaga do banco os trechos de um arquivo (não apaga o arquivo guardado em /files)
    def delete_document(self, filename:str) -> Any:

        return self._send(method="DELETE", path="documents/{filename}", params={"filename": filename})
