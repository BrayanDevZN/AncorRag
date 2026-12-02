"Caso de uso: perguntar à memória (busca os textos guardados e o agente responde)"
from tests.common import run, show, memory_add, memory_query

INSTANCE = "test_memory_query"
OTHER = "test_memory_query_other"


#A rota devolve {"response": texto do agente, "score": media dos scores dos textos}
def _answer(data) -> dict:

    assert isinstance(data, dict)
    assert isinstance(data["response"], str)
    assert data["response"].strip()
    assert isinstance(data["score"], float)
    assert 0 <= data["score"] <= 1

    return data


def test_memory_query():

    memory_add(INSTANCE, ["o usuario prefere cafe sem acucar", "o usuario mora em Recife"])

    result = memory_query("como o usuario toma cafe?", instance=INSTANCE)

    show(result)

    _answer(result)


#Sem instance, busca na memória de todas
def test_memory_query_all():

    result = memory_query("como o usuario toma cafe?")

    show(result)

    _answer(result)


#A memória de uma instância não aparece na busca de outra
def test_memory_query_other_instance():

    memory_add(OTHER, "o satelite entrou em orbita ontem")

    result = memory_query("como o usuario toma cafe?", instance=OTHER)

    show(result)

    assert result == "not found points"


#Sem textos para a instância, a rota devolve 201 com "not found points" (nao chama o agente)
def test_memory_query_without_texts():

    result = memory_query("como o usuario toma cafe?", instance="test_nao_existe")

    show(result)

    assert result == "not found points"


if __name__ == "__main__":
    run(test_memory_query, test_memory_query_all, test_memory_query_other_instance,
        test_memory_query_without_texts)
