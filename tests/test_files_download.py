"Caso de uso: baixar um arquivo guardado"
from tests.common import client, run, show, fails, SAMPLE


def test_download():

    client.upload(name="test_download.pdf", path=str(SAMPLE))

    result = client.download("test_download.pdf")

    show(result)

    assert result == SAMPLE.read_bytes()

    client.delete("test_download.pdf")


def test_download_with_content():

    client.upload(name="test_download.pdf", path=str(SAMPLE))

    result = client.download("test_download.pdf", with_content=True)

    show(result)

    assert result.startswith(b"%PDF")

    client.delete("test_download.pdf")


def test_download_not_found():

    error = fails(client.download, "test_nao_existe.pdf")

    assert error.status_code >= 400


if __name__ == "__main__":
    run(test_download, test_download_with_content, test_download_not_found)
