"(mcp) Caso de uso: apagar a memória de uma instância"
from tests.common import run, show
from tests.mcp.client import client


def test_memory_delete():

    client.add_memory("test_delete_memory", "o usuario prefere cafe sem acucar")

    result = client.delete_memory("test_delete_memory")

    show(result)

    assert result == {"status": True}


#Depois de apagar, a busca nessa instância não acha mais nada
def test_memory_delete_drops_texts():

    client.add_memory("test_delete_memory_drop", "o usuario prefere cafe sem acucar")
    client.delete_memory("test_delete_memory_drop")

    result = client.query_memory("como o usuario toma cafe?", instance="test_delete_memory_drop")

    show(result)

    assert result == "not found points"


#Apagar uma instância que nao tem memória nao e erro
def test_memory_delete_not_found():

    result = client.delete_memory("test_nao_existe")

    show(result)

    assert result == {"status": True}


if __name__ == "__main__":
    run(test_memory_delete, test_memory_delete_drops_texts, test_memory_delete_not_found)
