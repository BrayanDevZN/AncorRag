"Caso de uso: apagar do banco os trechos de um documento"
from tests.common import client, run, show, SAMPLE


def test_delete_document():

    client.add(name="test_delete_doc.pdf", path=str(SAMPLE))

    response = client.delete_document("test_delete_doc.pdf")

    show(response)

    assert response.status_code == 200
    assert response.json() == {"status": True}


#Apagar um documento que nao esta no banco nao e erro
def test_delete_document_not_found():

    response = client.delete_document("test_nao_existe.pdf")

    show(response)

    assert response.status_code == 200
    assert response.json() == {"status": True}


#Apagar o arquivo guardado tambem apaga os trechos dele no banco
def test_delete_file_also_drops_points():

    client.upload(name="test_delete_both.pdf", path=str(SAMPLE))
    client.add_from_storage("test_delete_both.pdf")

    response = client.delete("test_delete_both.pdf")

    show(response)

    assert response.status_code == 200
    assert response.json() == {"status": True}
    assert "test_delete_both.pdf" not in client.names().json()


if __name__ == "__main__":
    run(test_delete_document, test_delete_document_not_found, test_delete_file_also_drops_points)
