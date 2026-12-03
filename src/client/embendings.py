"Cliente da rota /embendings"
from typing import Any
from ._base import Base


class Embendings(Base):

    #Gera os vetores dos textos
    #Devolve {texto: vetor}, textos repetidos viram uma chave só
    def embendings(self, texts:list[str]) -> Any:

        return self._send(method="POST", path="embendings/", body=texts)

    #Compara a similaridade (cosseno) entre dois textos
    #Devolve um float, perto de 1 é parecido
    def similarity(self, text:str, check_text:str) -> Any:

        return self._send(method="GET", path="embendings/",
                          body={"text": text, "check_text": check_text})
