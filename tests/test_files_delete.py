"Caso de uso: apagar um arquivo guardado"
from tests.common import client, run, show, SAMPLE


def test_delete():

    client.upload(name="test_delete.pdf", path=str(SAMPLE))

    response = client.delete("test_delete.pdf")

    show(response)

    assert response.status_code == 200
    assert "test_delete.pdf" not in client.names().json()


def test_delete_not_found():

    response = client.delete("test_nao_existe.pdf")

    show(response)

    assert response.status_code >= 400


if __name__ == "__main__":
    run(test_delete, test_delete_not_found)
