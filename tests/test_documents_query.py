"Caso de uso: buscar trechos por similaridade"
from tests.common import client, run, show, SAMPLE

FILE = "test_query.pdf"


def _contents(response) -> list[str]:
    return [point["payload"]["content"] for point in response.json()["points"]]


def test_query():

    client.add(name=FILE, path=str(SAMPLE))

    response = client.query("onde o fundador comecou a cafeteria?")

    show(response)

    assert response.status_code == 200
    assert any("Pedra Azul" in text for text in _contents(response))


def test_query_by_file():

    response = client.query("quanto custa o cafe expresso?", file=FILE)

    show(response)

    assert response.status_code == 200
    assert response.json()["points"]
    assert all(p["payload"]["file_name"] == FILE for p in response.json()["points"])


def test_query_by_page():

    response = client.query("quanto custa o cafe expresso?", file=FILE, page=2)

    show(response)

    assert response.status_code == 200
    assert any("6 reais" in text for text in _contents(response))
    assert all(p["payload"]["page"] == 2 for p in response.json()["points"])


if __name__ == "__main__":
    run(test_query, test_query_by_file, test_query_by_page)
