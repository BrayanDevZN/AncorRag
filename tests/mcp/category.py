"(mcp) Caso de uso: registrar categorias, classificar textos nelas e apagar no final"
from tests.common import run, show
from tests.mcp.client import client

#Nomes naturais: o embedding compara o texto com o nome da categoria
#(se ja existir uma com o mesmo nome, o registro substitui e o teste apaga no final)
ESPORTES = "esportes: futebol, basquete, tenis, corrida, natacao, jogador, campeonato, torneio"
CULINARIA = "culinaria: receitas, cozinha, comida, ingredientes, tempero, chef, bolo, massa"
TECNOLOGIA = "tecnologia: computador, software, programacao, internet, smartphone, processador, inteligencia artificial"
SAUDE = "saude: medico, remedio, doenca, hospital, exames, vacina, sintomas, bem-estar"

CATEGORIES = [ESPORTES, CULINARIA, TECNOLOGIA, SAUDE]

#(texto, categoria esperada): 5 por categoria
CASES = [
    ("o time de futebol venceu o campeonato", ESPORTES),
    ("ele corre maratonas e treina natacao", ESPORTES),
    ("o jogador de basquete marcou 30 pontos", ESPORTES),
    ("a final da copa do mundo foi emocionante", ESPORTES),
    ("o tenista ganhou o torneio", ESPORTES),

    ("receita de bolo de chocolate com cobertura", CULINARIA),
    ("tempere a carne com sal e alho antes de assar", CULINARIA),
    ("como fazer macarrao ao molho de tomate", CULINARIA),
    ("misture a farinha com os ovos e o leite", CULINARIA),
    ("o chef preparou um risoto de cogumelos", CULINARIA),

    ("o novo processador tem mais nucleos e consome menos energia", TECNOLOGIA),
    ("aprenda a programar em python e criar APIs", TECNOLOGIA),
    ("o smartphone lancou com camera de 200 megapixels", TECNOLOGIA),
    ("inteligencia artificial e redes neurais", TECNOLOGIA),
    ("atualizacao de software corrige falha de seguranca no sistema", TECNOLOGIA),

    ("o medico receitou remedio para a febre", SAUDE),
    ("beber agua e dormir bem faz bem para a saude", SAUDE),
    ("o paciente fez exames de sangue no hospital", SAUDE),
    ("vacina previne doencas infecciosas", SAUDE),
    ("dor de cabeca e sintomas de gripe", SAUDE),
]


def test_category():

    try:

        #Registra as 4 categorias
        result = client.add_category(CATEGORIES)
        show(result)
        assert result == {"status": True}

        names = client.category_names()
        assert all(c in names for c in CATEGORIES), names

        #20 consultas: compara o resultado com o esperado
        failed = []

        for text, expected in CASES:

            result = client.query_category(text) or {"category": None, "score": 0.0}
            ok = result["category"] == expected
            print(f"  {'ok  ' if ok else 'FAIL'} {expected[:10]:10} <- {str(result['category'])[:10]:10} {result['score']:.3f}  {text}")

            if not ok:
                failed.append((text, expected, result["category"]))

        assert not failed, f"{len(failed)}/{len(CASES)} divergentes: {failed}"

    finally:

        #Apaga as categorias ao final, mesmo se o teste falhar
        for category in CATEGORIES:
            client.delete_category(category)

    names = client.category_names()
    assert not any(c in names for c in CATEGORIES), names


if __name__ == "__main__":
    run(test_category)
