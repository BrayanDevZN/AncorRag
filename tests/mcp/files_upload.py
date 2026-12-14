"(mcp) Caso de uso: guardar o arquivo bruto no servidor"
from tests.common import run, show, fails, SAMPLE
from tests.mcp.client import client


def test_upload_by_path():

    result = client.upload(name="test_path.pdf", path=str(SAMPLE))

    show(result)

    assert "test_path.pdf" in client.names()

    client.delete("test_path.pdf")


def test_upload_by_bytes():

    result = client.upload(name="test_bytes.pdf", content=SAMPLE.read_bytes())

    show(result)

    assert "test_bytes.pdf" in client.names()

    client.delete("test_bytes.pdf")


def test_upload_without_file():

    fails(client.upload)


if __name__ == "__main__":
    run(test_upload_by_path, test_upload_by_bytes, test_upload_without_file)
