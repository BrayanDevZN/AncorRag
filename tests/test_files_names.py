"Caso de uso: listar os nomes dos arquivos guardados"
from tests.common import client, run, show, SAMPLE


def test_names():

    client.upload(name="test_names.pdf", path=str(SAMPLE))

    response = client.names()

    show(response)

    assert response.status_code == 200
    assert "test_names.pdf" in response.json()

    client.delete("test_names.pdf")


if __name__ == "__main__":
    run(test_names)
