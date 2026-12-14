"(mcp) Caso de uso: guardar textos na memória de uma instância"
from tests.common import run, show, fails
from tests.mcp.client import client

INSTANCE = "test_memory_add"


#Um texto só
def test_memory_add():

    result = client.add_memory(INSTANCE, "o usuario prefere cafe sem acucar")

    show(result)

    assert result == {"status": True}


#Uma lista de textos de uma vez
def test_memory_add_list():

    result = client.add_memory(INSTANCE, ["mora em Recife", "trabalha com dados"])

    show(result)

    assert result == {"status": True}


#Conteúdo vazio: o mcp recusa a chamada da tool
def test_memory_add_without_body():

    error = fails(client.add_memory, INSTANCE, None)

    assert "content" in str(error)


if __name__ == "__main__":
    run(test_memory_add, test_memory_add_list, test_memory_add_without_body)
