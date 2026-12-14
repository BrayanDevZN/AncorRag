"(mcp) Caso de uso: enviar um arquivo que não é pdf (csv), ler, dividir e salvar no banco"
from tests.common import run, show, SAMPLE_CSV, SAMPLE_MD, SAMPLE_TXT
from tests.mcp.client import client

FILE = "test_csv_query.csv"


def test_csv_add_by_path():

    result = client.add(name="test_csv_path.csv", path=str(SAMPLE_CSV))

    show(result)

    assert result == {"status": True}

    client.delete_document("test_csv_path.csv")


def test_csv_add_by_bytes():

    result = client.add(name="test_csv_bytes.csv", content=SAMPLE_CSV.read_bytes())

    show(result)

    assert result == {"status": True}

    client.delete_document("test_csv_bytes.csv")


def test_csv_add_from_storage():

    client.upload(name="test_csv_storage.csv", path=str(SAMPLE_CSV))

    result = client.add_from_storage("test_csv_storage.csv")

    show(result)

    assert result == {"status": True}

    client.delete("test_csv_storage.csv")


#md e txt seguem o mesmo caminho do csv (texto, sem página)
def test_text_types_add():

    for name, sample in (("test_text.md", SAMPLE_MD), ("test_text.txt", SAMPLE_TXT)):

        result = client.add(name=name, path=str(sample))

        show(result)

        assert result == {"status": True}

        client.delete_document(name)


#O csv não tem página: a pergunta filtra só pelo arquivo
def test_csv_query():

    client.add(name=FILE, path=str(SAMPLE_CSV))

    result = client.query("quanto custa a torta de limao?", file=FILE)

    show(result)

    assert isinstance(result, dict)
    assert isinstance(result["response"], str)
    assert result["response"].strip()
    assert 0 <= result["score"] <= 1


def test_csv_delete_document():

    result = client.delete_document(FILE)

    show(result)

    result = client.query("quanto custa a torta de limao?", file=FILE)

    assert result == "not found points"


if __name__ == "__main__":
    run(test_csv_add_by_path, test_csv_add_by_bytes, test_csv_add_from_storage,
        test_text_types_add, test_csv_query, test_csv_delete_document)
