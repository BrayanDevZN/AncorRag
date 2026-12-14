"(mcp) Caso de uso: salvar no banco um arquivo que já está guardado no servidor"
from tests.common import run, show, fails, SAMPLE
from tests.mcp.client import client


def test_add_from_storage():

    client.upload(name="test_storage.pdf", path=str(SAMPLE))

    result = client.add_from_storage("test_storage.pdf")

    show(result)

    assert result == {"status": True}

    client.delete("test_storage.pdf")


def test_add_from_storage_not_found():

    error = fails(client.add_from_storage, "test_nao_existe.pdf")

    assert error.status_code >= 400


if __name__ == "__main__":
    run(test_add_from_storage, test_add_from_storage_not_found)
