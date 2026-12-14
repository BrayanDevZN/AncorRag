"(mcp) Caso de uso: listar os nomes dos arquivos guardados"
from tests.common import run, show, SAMPLE
from tests.mcp.client import client


def test_names():

    client.upload(name="test_names.pdf", path=str(SAMPLE))

    result = client.names()

    show(result)

    assert "test_names.pdf" in result

    client.delete("test_names.pdf")


if __name__ == "__main__":
    run(test_names)
