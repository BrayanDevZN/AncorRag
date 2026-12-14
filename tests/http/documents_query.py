"Caso de uso: perguntar aos documentos (busca os trechos e o agente responde)"
from tests.common import run, show, SAMPLE
from tests.http.client import client

FILE = "test_query.pdf"


#A rota devolve {"response": texto do agente, "score": media dos scores dos trechos}
def _answer(data) -> dict:

    assert isinstance(data, dict)
    assert isinstance(data["response"], str)
    assert data["response"].strip()
    assert isinstance(data["score"], float)
    assert 0 <= data["score"] <= 1

    return data


def test_query():

    client.add(name=FILE, path=str(SAMPLE))

    result = client.query("onde o fundador comecou a cafeteria?")

    show(result)

    _answer(result)


def test_query_by_file():

    result = client.query("quanto custa o cafe expresso?", file=FILE)

    show(result)

    _answer(result)


def test_query_by_page():

    result = client.query("quanto custa o cafe expresso?", file=FILE, page=2)

    show(result)

    _answer(result)


#Sem trechos para o arquivo, a rota devolve 201 com "not found points" (nao chama o agente)
def test_query_without_passages():

    result = client.query("quanto custa o cafe expresso?", file="test_nao_existe.pdf")

    show(result)

    assert result == "not found points"


if __name__ == "__main__":
    run(test_query, test_query_by_file, test_query_by_page, test_query_without_passages)
