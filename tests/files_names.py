"Caso de uso: listar os nomes dos arquivos guardados"
from tests.common import client, run, show, SAMPLE


def test_names():

    client.upload(name="test_names.pdf", path=str(SAMPLE))

    result = client.names()

    show(result)

    assert "test_names.pdf" in result

    client.delete("test_names.pdf")


if __name__ == "__main__":
    run(test_names)
