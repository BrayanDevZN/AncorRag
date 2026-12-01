"Caso de uso: baixar um arquivo guardado"
from tests.common import client, run, show, SAMPLE


def test_download():

    client.upload(name="test_download.pdf", path=str(SAMPLE))

    response = client.download("test_download.pdf")

    show(response)

    assert response.status_code == 200
    assert response.content == SAMPLE.read_bytes()

    client.delete("test_download.pdf")


def test_download_with_content():

    client.upload(name="test_download.pdf", path=str(SAMPLE))

    response = client.download("test_download.pdf", with_content=True)

    show(response)

    assert response.status_code == 200
    assert response.content.startswith(b"%PDF")

    client.delete("test_download.pdf")


def test_download_not_found():

    response = client.download("test_nao_existe.pdf")

    show(response)

    assert response.status_code >= 400


if __name__ == "__main__":
    run(test_download, test_download_with_content, test_download_not_found)
