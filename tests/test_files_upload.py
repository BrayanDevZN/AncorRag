"Caso de uso: guardar o arquivo bruto no servidor"
from tests.common import client, run, show, SAMPLE
from src.exceptions import ClientAncorError


def test_upload_by_path():

    response = client.upload(name="test_path.pdf", path=str(SAMPLE))

    show(response)

    assert response.status_code == 200
    assert "test_path.pdf" in client.names().json()

    client.delete("test_path.pdf")


def test_upload_by_bytes():

    response = client.upload(name="test_bytes.pdf", content=SAMPLE.read_bytes())

    show(response)

    assert response.status_code == 200
    assert "test_bytes.pdf" in client.names().json()

    client.delete("test_bytes.pdf")


def test_upload_without_file():

    try:
        client.upload()
    except ClientAncorError as error:
        print(f"  error: {error}")
        return

    raise AssertionError("expected ClientAncorError")


if __name__ == "__main__":
    run(test_upload_by_path, test_upload_by_bytes, test_upload_without_file)
