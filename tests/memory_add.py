"Caso de uso: guardar textos na memória de uma instância"
from tests.common import run, show, fails, memory_add

INSTANCE = "test_memory_add"


#Um texto só
def test_memory_add():

    result = memory_add(INSTANCE, "o usuario prefere cafe sem acucar")

    show(result)

    assert result == {"status": True}


#Uma lista de textos de uma vez
def test_memory_add_list():

    result = memory_add(INSTANCE, ["mora em Recife", "trabalha com dados"])

    show(result)

    assert result == {"status": True}


#Corpo vazio: a api recusa com 422
def test_memory_add_without_body():

    error = fails(memory_add, INSTANCE, None)

    assert error.status_code == 422


if __name__ == "__main__":
    run(test_memory_add, test_memory_add_list, test_memory_add_without_body)
