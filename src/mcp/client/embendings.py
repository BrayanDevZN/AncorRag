"Cliente das tools de embendings"
from typing import Any
from ._base import Base


class Embendings(Base):

    #Gera os vetores dos textos
    #Devolve {texto: vetor}, textos repetidos viram uma chave só
    def embendings(self, texts:list[str]) -> Any:

        return self._call_(tool="embendings", arguments={"texts": texts})

    #Compara a similaridade (cosseno) entre dois textos
    #Devolve um float, perto de 1 é parecido
    def similarity(self, text:str, check_text:str) -> Any:

        return self._call_(tool="similarity", arguments={"text": text, "check_text": check_text})

    #Ordena os trechos pela relevância para a pergunta (precisa do modelo de reranking configurado)
    def reranking(self, question:str, chunks:list[str]) -> Any:

        return self._call_(tool="reranking", arguments={"question": question, "chunks": chunks})
