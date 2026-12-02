"Caso de uso: enviar um pdf para ser lido, dividido e salvo no banco"
from tests.common import client, run, show, SAMPLE


def test_add_by_path():

    result = client.add(name="test_add_path.pdf", path=str(SAMPLE))

    show(result)

    assert result == {"status": True}


def test_add_by_bytes():

    result = client.add(name="test_add_bytes.pdf", content=SAMPLE.read_bytes())

    show(result)

    assert result == {"status": True}


if __name__ == "__main__":
    run(test_add_by_path, test_add_by_bytes)
