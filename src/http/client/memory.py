"Cliente da rota /memory"
from typing import Any
from ._base import Base


class Memory(Base):

    #Guarda um texto (ou uma lista de textos) na memória de uma instância (ex.: um usuário ou sessão)
    def add_memory(self, instance:str, content:str|list[str]) -> Any:

        return self._send(method="POST", path="memory/{instance}", params={"instance": instance}, body=content)

    #Pergunta à memória (sem instance, busca em todas)
    #Devolve {"response": texto, "score": float} ("response" só vem se o agent estiver configurado), ou "not found points" se nada passar do score mínimo
    #(a geração do modelo local pode demorar, por isso o timeout maior)
    def query_memory(self, question:str, instance:str|None=None, timeout:int=300) -> Any:

        return self._send(method="GET", path="memory/", body=question,
                          query={"instance": instance}, timeout=timeout)

    #Apaga toda a memória de uma instância
    def delete_memory(self, instance:str) -> Any:

        return self._send(method="DELETE", path="memory/{instance}", params={"instance": instance})
