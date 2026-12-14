"(mcp) Caso de uso: baixar um arquivo guardado"
from tests.common import run, show, fails, SAMPLE, SAMPLE_CSV, SAMPLE_MD, SAMPLE_TXT
from tests.mcp.client import client

#extensão -> (arquivo de exemplo, media type esperado na resposta)
TYPES = {
    "pdf": (SAMPLE, "application/pdf"),
    "csv": (SAMPLE_CSV, "text/csv"),
    "md": (SAMPLE_MD, "text/markdown"),
    "txt": (SAMPLE_TXT, "text/plain"),
}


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


#Cada tipo volta com os mesmos bytes que foram enviados (e como bytes, não como json)
def test_download_other_types():

    for ext, (sample, _) in TYPES.items():

        name = f"test_download_{ext}.{ext}"

        client.upload(name=name, path=str(sample))

        assert client.download(name) == sample.read_bytes()
        assert client.download(name, with_content=True) == sample.read_bytes()

        client.delete(name)


#O media type devolvido pela tool acompanha a extensão (o pdf vai em base64, os outros como texto)
def test_download_media_type():

    for ext, (sample, media) in TYPES.items():

        name = f"test_media_{ext}.{ext}"

        client.upload(name=name, path=str(sample))

        data = client._call_(tool="download_file", arguments={"file": name})

        print(f"  {ext}: {data['media']}")

        assert data["media"] == media
        assert data["is_base64"] == (ext == "pdf")

        client.delete(name)


def test_download_not_found():

    error = fails(client.download, "test_nao_existe.pdf")

    assert error.status_code >= 400


if __name__ == "__main__":
    run(test_download, test_download_with_content, test_download_other_types,
        test_download_media_type, test_download_not_found)
