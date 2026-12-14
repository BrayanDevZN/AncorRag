"Caso de uso: gerar embendings e comparar a similaridade entre textos"
from tests.common import run, show, fails
from tests.http.client import client

SIZE = 384   # tamanho do vetor (database.size no rag.yaml)


#Gera os vetores: devolve {texto: vetor}
def test_embendings():

    texts = ["cafeteria", "expresso"]

    result = client.embendings(texts)

    show({text: f"<{len(vector)} floats>" for text, vector in result.items()})

    assert list(result) == texts

    for vector in result.values():
        assert len(vector) == SIZE
        assert all(isinstance(value, float) for value in vector)


#Textos repetidos viram uma chave só (o resultado é um dict)
def test_embendings_repeated():

    result = client.embendings(["cafe", "cafe"])

    assert list(result) == ["cafe"]


#Texto igual tem similaridade ~1
def test_similarity_equal():

    result = client.similarity("quanto custa o cafe?", "quanto custa o cafe?")

    show(result)

    assert isinstance(result, float)
    assert result > 0.99


#Textos parecidos pontuam mais que textos sem relação
def test_similarity_order():

    text = "quanto custa o cafe expresso?"

    close = client.similarity(text, "qual o preco do expresso?")

    far = client.similarity(text, "o satelite entrou em orbita ontem")

    show({"parecido": close, "diferente": far})

    assert close > far


#Falta um dos campos obrigatórios: a api recusa com 422
#(o cliente sempre manda os dois, então a chamada é direta na rota)
def test_similarity_missing_field():

    error = fails(client._send, method="GET", path="embendings/", body={"text": "so um texto"})

    assert error.status_code == 422


if __name__ == "__main__":
    run(test_embendings, test_embendings_repeated, test_similarity_equal,
        test_similarity_order, test_similarity_missing_field)
