"(mcp) Caso de uso: apagar um arquivo guardado"
from tests.common import run, show, fails, SAMPLE
from tests.mcp.client import client


def test_delete():

    client.upload(name="test_delete.pdf", path=str(SAMPLE))

    result = client.delete("test_delete.pdf")

    show(result)

    assert "test_delete.pdf" not in client.names()


def test_delete_not_found():

    error = fails(client.delete, "test_nao_existe.pdf")

    assert error.status_code >= 400


if __name__ == "__main__":
    run(test_delete, test_delete_not_found)
