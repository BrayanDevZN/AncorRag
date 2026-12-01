"Caso de uso: perguntar aos documentos (busca os trechos e o agente responde)"
from tests.common import client, run, show, SAMPLE

FILE = "test_query.pdf"


#A rota devolve {"response": texto do agente, "score": media dos scores dos trechos}
def _answer(response) -> dict:

    data = response.json()

    assert isinstance(data, dict)
    assert isinstance(data["response"], str)
    assert data["response"].strip()
    assert isinstance(data["score"], float)
    assert 0 <= data["score"] <= 1

    return data


def test_query():

    client.add(name=FILE, path=str(SAMPLE))

    response = client.query("onde o fundador comecou a cafeteria?")

    show(response)

    assert response.status_code == 200
    _answer(response)


def test_query_by_file():

    response = client.query("quanto custa o cafe expresso?", file=FILE)

    show(response)

    assert response.status_code == 200
    _answer(response)


def test_query_by_page():

    response = client.query("quanto custa o cafe expresso?", file=FILE, page=2)

    show(response)

    assert response.status_code == 200
    _answer(response)


#Sem trechos para o arquivo, a rota devolve 201 com "not found points" (nao chama o agente)
def test_query_without_passages():

    response = client.query("quanto custa o cafe expresso?", file="test_nao_existe.pdf")

    show(response)

    assert response.status_code == 201
    assert response.json() == "not found points"


if __name__ == "__main__":
    run(test_query, test_query_by_file, test_query_by_page, test_query_without_passages)
