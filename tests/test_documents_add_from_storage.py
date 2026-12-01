"Caso de uso: salvar no banco um arquivo que já está guardado no servidor"
from tests.common import client, run, show, SAMPLE


def test_add_from_storage():

    client.upload(name="test_storage.pdf", path=str(SAMPLE))

    response = client.add_from_storage("test_storage.pdf")

    show(response)

    assert response.status_code == 200
    assert response.json() == {"status": True}

    client.delete("test_storage.pdf")


def test_add_from_storage_not_found():

    response = client.add_from_storage("test_nao_existe.pdf")

    show(response)

    assert response.status_code >= 400


if __name__ == "__main__":
    run(test_add_from_storage, test_add_from_storage_not_found)
