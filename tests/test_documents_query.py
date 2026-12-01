"Caso de uso: perguntar aos documentos (busca os trechos e o agente responde)"
from tests.common import client, run, show, SAMPLE

FILE = "test_query.pdf"


#A rota devolve o texto da resposta do agente (uma string em json)
def _answer(response) -> str:

    answer = response.json()

    assert isinstance(answer, str)
    assert answer.strip()

    return answer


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


#Sem trechos para o arquivo, o agente deve dizer que nao encontrou (sem inventar)
def test_query_without_passages():

    response = client.query("quanto custa o cafe expresso?", file="test_nao_existe.pdf")

    show(response)

    assert response.status_code == 200
    _answer(response)


if __name__ == "__main__":
    run(test_query, test_query_by_file, test_query_by_page, test_query_without_passages)
