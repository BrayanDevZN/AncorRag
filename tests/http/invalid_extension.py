"Caso de uso: arquivo com extensão não permitida (só .pdf, .md, .csv e .txt entram)"
from tests.common import run, show, fails
from tests.http.client import client

#Arquivos vazios, de propósito: o que vale é só a extensão
INVALID = ["test_empty.exe", "test_empty.png", "test_empty.json", "test_empty"]


#A api devolve o erro do handler como 501 com "409: Invalid file" no detail
def _rejected(error) -> None:

    assert error.status_code >= 400
    assert "Invalid file" in str(error)


def test_add_invalid_extension():

    for name in INVALID:

        error = fails(client.add, name=name, content=b"")

        _rejected(error)


def test_upload_invalid_extension():

    for name in INVALID:

        error = fails(client.upload, name=name, content=b"")

        _rejected(error)

        #Não pode ter sido guardado no servidor
        assert name not in client.names()


#Extensão em maiúsculas ou com texto depois do ponto também é recusada
def test_invalid_extension_lookalikes():

    for name in ["test_empty.pdfx", "test_empty.txt.exe", "test_empty.PDF.png"]:

        error = fails(client.upload, name=name, content=b"")

        _rejected(error)


#Permitida e vazia: a extensão passa (o arquivo em si é outra história)
def test_upload_allowed_extension_empty():

    result = client.upload(name="test_empty.txt", content=b"")

    show(result)

    assert "test_empty.txt" in client.names()

    client.delete("test_empty.txt")


if __name__ == "__main__":
    run(test_add_invalid_extension, test_upload_invalid_extension,
        test_invalid_extension_lookalikes, test_upload_allowed_extension_empty)
