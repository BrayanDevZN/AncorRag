"Cliente das tools de category"
from typing import Any
from ._base import Base


class Category(Base):

    #Registra uma categoria (texto) ou uma lista de categorias
    #Registrar de novo uma categoria com o mesmo nome a substitui
    def add_category(self, categorys:str|list[str]) -> Any:

        return self._call_(tool="add_category", arguments={"categorys": categorys})

    #Classifica um texto na categoria mais próxima
    #Devolve {"category": nome, "score": float}, ou None se nenhuma passar do score mínimo
    def query_category(self, text:str) -> Any:

        return self._call_(tool="query_category", arguments={"text": text})

    #Lista o nome de todas as categorias registradas
    def category_names(self) -> list[str]:

        return self._call_(tool="category_names")

    #Apaga uma categoria
    def delete_category(self, category:str) -> Any:

        return self._call_(tool="delete_category", arguments={"category": category})
