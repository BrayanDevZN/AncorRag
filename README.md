<h1 align="center">ancor</h1>

<p align="center">
  <img src="assets/logo.svg" alt="Logo do ancor: uma âncora sobre um documento ligada a pontos de busca vetorial" width="160" height="160">
</p>

<p align="center">
  API de RAG para PDFs: envie documentos, o ancor divide em trechos, gera embeddings e guarda no Qdrant.<br>
  Depois é só perguntar e ele devolve os trechos mais parecidos. Roda 100% local, sem serviço externo.
</p>

<p align="center">
  <a href="https://github.com/BrayanDevZN/AncorRag/actions/workflows/build.yaml"><img alt="CI" src="https://github.com/BrayanDevZN/AncorRag/actions/workflows/build.yaml/badge.svg"></a>
  <img alt="GitHub Actions" src="https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white">
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.143-009688?logo=fastapi&logoColor=white">
  <img alt="Uvicorn" src="https://img.shields.io/badge/Uvicorn-0.54-2094F3">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-2.14-E92063?logo=pydantic&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/Typer-0.29-2F9C95?logo=typer&logoColor=white">
</p>

<p align="center">
  <img alt="Qdrant" src="https://img.shields.io/badge/Qdrant-1.20-DC244C?logo=qdrant&logoColor=white">
  <img alt="Sentence Transformers" src="https://img.shields.io/badge/Sentence_Transformers-6.3-FFD21E?logo=huggingface&logoColor=black">
  <img alt="LangChain" src="https://img.shields.io/badge/LangChain_Text_Splitters-1.2-1C3C3C?logo=langchain&logoColor=white">
  <img alt="pypdf" src="https://img.shields.io/badge/pypdf-7.2-B71C1C">
</p>

<p align="center">
  <img alt="Requests" src="https://img.shields.io/badge/Requests-2.34-2B7BB9">
  <img alt="PyYAML" src="https://img.shields.io/badge/PyYAML-6.0-CB171E?logo=yaml&logoColor=white">
  <img alt="python-dotenv" src="https://img.shields.io/badge/python--dotenv-1.2-ECD53F?logo=dotenv&logoColor=black">
  <img alt="WatchGuardian" src="https://img.shields.io/badge/WatchGuardian-0.2-6E56CF">
</p>

---

## Como funciona

```
 PDF ──► pypdf ──► chunks ──► embeddings ──► Qdrant
         (texto     (400 chars,  (MiniLM        (cosseno)
         por página) overlap 60)  multilíngue)        │
                                                      ▼
 pergunta ──► embedding ──► busca por similaridade ──► trechos + arquivo + página
```

1. **Upload:** o PDF chega por `POST /documents/` (ou já está guardado em `/files`).
2. **Leitura e divisão:** o `pypdf` extrai o texto de cada página e o `RecursiveCharacterTextSplitter` do LangChain corta em trechos, guardando `file_name`, `page` e `created_at`.
3. **Embedding:** o `sentence-transformers` (`paraphrase-multilingual-MiniLM-L12-v2`, 384 dimensões) transforma cada trecho em um vetor.
4. **Armazenamento:** os vetores vão para uma collection do Qdrant. Sem `url` no yaml, o Qdrant roda em disco (`src/data/db`); com `url`, usa um servidor.
5. **Busca:** a pergunta vira vetor e o Qdrant devolve os trechos mais próximos (`limit` e `score` configuráveis), com filtro opcional por arquivo e página.

Toda requisição passa por um middleware que exige `Authorization: Bearer <api_key>` e aplica limite de requisições por IP e global (por minuto).

## Instalação

Requer Python 3.12 ou superior.

```bash
git clone https://github.com/BrayanDevZN/AncorRag.git
cd AncorRag
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

A instalação traz o servidor, o comando `ancor` e o cliente Python. Na primeira execução, o modelo de embeddings é baixado do Hugging Face.

## Configuração

O servidor lê um yaml (por padrão `rag.yaml` na raiz). Todos os campos têm valor padrão, exceto `config.api_key`.

```yaml
database:
  url:                      # vazio = Qdrant local em disco
  db_key:                   # api key do Qdrant (se usar servidor)
  collection_name: rag_data
  size: 384                 # dimensão do vetor (deve bater com o modelo)
  env_file:                 # caminho de um .env

chunking:
  size: 400
  overlap: 60

search:
  limit: 3                  # quantos trechos devolver
  score: 0.4                # similaridade mínima
  field: and                # filtros file/page combinados com "and" ou "or"

model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

config:
  api_key: "{API_KEY}"      # "{NOME}" é lido da variável de ambiente NOME
  host: 0.0.0.0
  port: 8000
  rate_limit: 100           # requisições por minuto, por IP
  global_rate_limit: 10000  # requisições por minuto, no total
```

Valores no formato `"{NOME}"` são trocados pela variável de ambiente `NOME`. `database.url` e `database.db_key`, se vazios, são lidos das variáveis `url_db` e `db_key`.

## Uso

### Linha de comando

```bash
ancor run                          # usa ./rag.yaml
ancor -f outro.yaml run            # yaml específico
ancor --env_file .env run          # carrega variáveis de um .env
ancor -d run                       # em segundo plano (logs em ancor.log)
```

| Flag | O que faz |
|---|---|
| `-f`, `--file` | Caminho do yaml. Sem ela, usa `rag.yaml` na raiz. |
| `--env_file` | Caminho do `.env`. Vale mais que o `database.env_file` do yaml. |
| `-d`, `--detach` | Sobe em segundo plano, espera o servidor responder e mostra a URL e o PID. Para parar: `kill <pid>`. |

O `run` é obrigatório e vai por último. Ao iniciar, o servidor loga a URL, por exemplo `Server running at http://localhost:8000`.

### API

Todas as rotas pedem o header `Authorization: Bearer <api_key>`.

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/health/` | Verifica se a API está no ar |
| `POST` | `/files/` | Guarda um arquivo bruto no servidor |
| `GET` | `/files/names` | Lista os arquivos guardados |
| `GET` | `/files/{file}` | Baixa um arquivo (`?with_content=true` devolve os bytes) |
| `DELETE` | `/files/{file}` | Apaga um arquivo |
| `POST` | `/documents/` | Envia um PDF, divide e salva no banco |
| `POST` | `/documents/file/{filename}` | Salva no banco um arquivo que já está em `/files` |
| `GET` | `/documents/?file=&page=` | Busca por similaridade. O corpo é a pergunta, como texto JSON |

```bash
curl -H "Authorization: Bearer $API_KEY" -F "file=@manual.pdf" http://localhost:8000/documents/

curl -X GET -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '"quanto custa o café expresso?"' "http://localhost:8000/documents/?file=manual.pdf&page=2"
```

### Cliente Python

O pacote traz um cliente que já envia a api key em todas as chamadas.

```python
from src.client.manage import Manage

client = Manage(url="http://localhost:8000", api_key="minha-chave")

client.health()                                    # testa a conexão (tenta 3 vezes)

client.add(path="manual.pdf")                      # lê o arquivo e envia
client.add(name="manual.pdf", content=pdf_bytes)   # ou envia bytes brutos

resposta = client.query("quanto custa o café expresso?", file="manual.pdf", page=2)
print(resposta.json()["points"])

client.upload(path="manual.pdf")                   # guarda o arquivo bruto
client.names().json()                              # ["manual.pdf"]
client.download("manual.pdf").content
client.delete("manual.pdf")
client.add_from_storage("manual.pdf")              # salva no banco um arquivo já guardado
```

Os métodos devolvem a `requests.Response`. Erros de rede ou de uso viram `ClientAncorError`.

## Estrutura

```
src/
├── cli.py            # comando ancor
├── server.py         # monta o FastAPI (objetos, rotas, middleware, uvicorn)
├── schema.py         # modelo do yaml, com os valores padrão
├── config/           # leitura do yaml e do .env
├── database/         # Qdrant: conexão, inserção e busca
├── utils/            # leitura do PDF, chunks e embeddings
├── midlleware/       # api key e rate limit
├── handles/          # rotas: /documents, /files, /health
└── client/           # cliente Python (um arquivo por rota)
tests/                # um arquivo por caso de uso + main.py
```

## Testes

Os testes chamam a API de verdade pelo cliente, então o servidor precisa estar rodando em `http://127.0.0.1:8000` com a chave `dev-local-key` (a do `rag.yaml` de exemplo).

```bash
ancor -d run                       # sobe o servidor em segundo plano
python -m tests.main               # roda todos os arquivos de teste
python -m tests.main health files  # só os arquivos cujo nome contém essas palavras
```

Cada teste imprime a resposta retornada. Se algum falhar, o erro é levantado e a execução para. O `tests/sample.pdf` é um PDF fictício de 3 páginas usado nos testes.

Os testes de `documents` deixam trechos no banco, porque ainda não existe rota para apagar documentos.

## CI

O workflow [`build.yaml`](.github/workflows/build.yaml) roda a cada push e pull request na `main`: instala as dependências e o pacote, sobe o servidor com `ancor -d run` e executa `python -m tests.main`.
