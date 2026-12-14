"Cliente das tools de documents"
from typing import Any
from ._base import Base


class Documents(Base):

    #Envia o arquivo para ser lido, dividido e salvo no banco
    #Passe os bytes (content + name) ou o caminho (path)
    def add(self, name:str|None=None, content:bytes|None=None, path:str|None=None) -> Any:

        name, content = self._file_(name=name, content=content, path=path)

        return self._call_(tool="add_document", arguments={
            "filename": name, "content": self._encode_(content), "is_base64": True})

    #Salva no banco um arquivo que já está no servidor (em /files)
    def add_from_storage(self, filename:str) -> Any:

        return self._call_(tool="add_document_from_storage", arguments={"filename": filename})

    #Pergunta aos documentos: busca os trechos e o agente responde com base neles
    #Devolve {"response": texto, "score": float} ("response" só vem se o agent estiver configurado), ou "not found points" se não achar trechos
    #(a geração do modelo local pode demorar, por isso o timeout maior)
    def query(self, question:str, file:str|None=None, page:int|None=None,
              timeout:int=300) -> Any:

        return self._call_(tool="query_document", timeout=timeout,
                           arguments={"question": question, "file": file, "page": page})

    #Apaga do banco os trechos de um arquivo (não apaga o arquivo guardado em /files)
    def delete_document(self, filename:str) -> Any:

        return self._call_(tool="delete_document", arguments={"filename": filename})
