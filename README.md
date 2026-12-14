<h1 align="center">ancor</h1>

<p align="center">
  <img src="assets/logo.svg" alt="Logo do ancor: uma âncora sobre um documento ligada a pontos de busca vetorial" width="160" height="160">
</p>

<p align="center">
  API de RAG para documentos (PDF, Markdown, CSV e TXT): envie arquivos, o ancor divide em trechos, gera embeddings e guarda no Qdrant.<br>
  Depois é só perguntar: ele busca os trechos mais parecidos e um modelo de linguagem responde com base neles.<br>
  Roda 100% local, sem serviço externo.
</p>

<p align="center">
  <a href="https://github.com/BrayanDevZN/AncorRag/actions/workflows/build.yaml"><img alt="CI" src="https://github.com/BrayanDevZN/AncorRag/actions/workflows/build.yaml/badge.svg"></a>
  <img alt="100% local" src="https://img.shields.io/badge/100%25-local-2ECC71?style=for-the-badge">
  <img alt="RAG" src="https://img.shields.io/badge/RAG-PDF_MD_CSV_TXT-FF6F00?style=for-the-badge">
</p>

<p align="center">
  <b>API</b><br>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=FFD43B">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.143-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="Uvicorn" src="https://img.shields.io/badge/Uvicorn-0.54-2094F3?style=for-the-badge&logo=gunicorn&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/Pydantic-2.14-E92063?style=for-the-badge&logo=pydantic&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/Typer-0.29-2F9C95?style=for-the-badge&logo=typer&logoColor=white">
</p>

<p align="center">
  <b>Busca vetorial e embeddings</b><br>
  <img alt="Qdrant" src="https://img.shields.io/badge/Qdrant-1.20-DC244C?style=for-the-badge&logo=qdrant&logoColor=white">
  <img alt="Sentence Transformers" src="https://img.shields.io/badge/Sentence_Transformers-6.3-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black">
  <img alt="LangChain Text Splitters" src="https://img.shields.io/badge/LangChain_Splitters-1.2-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white">
  <img alt="pypdf" src="https://img.shields.io/badge/pypdf-7.2-B71C1C?style=for-the-badge&logo=adobeacrobatreader&logoColor=white">
  <img alt="DiskCache" src="https://img.shields.io/badge/DiskCache-5.6-4B8BBE?style=for-the-badge&logo=sqlite&logoColor=white">
</p>

<p align="center">
  <b>Agente (LLM)</b><br>
  <img alt="Transformers" src="https://img.shields.io/badge/Transformers-5.24-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black">
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2.15-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white">
  <img alt="LangChain" src="https://img.shields.io/badge/LangChain-1.5-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white">
  <img alt="OpenAI API" src="https://img.shields.io/badge/API_OpenAI--compatível-412991?style=for-the-badge&logo=openai&logoColor=white">
  <img alt="Qwen" src="https://img.shields.io/badge/Qwen2.5-3B-615CED?style=for-the-badge&logo=alibabacloud&logoColor=white">
  <img alt="Ollama" src="https://img.shields.io/badge/Ollama-suportado-000000?style=for-the-badge&logo=ollama&logoColor=white">
</p>

<p align="center">
  <b>Utilitários e CI</b><br>
  <img alt="Requests" src="https://img.shields.io/badge/Requests-2.34-2B7BB9?style=for-the-badge&logo=python&logoColor=white">
  <img alt="PyYAML" src="https://img.shields.io/badge/PyYAML-6.0-CB171E?style=for-the-badge&logo=yaml&logoColor=white">
  <img alt="python-dotenv" src="https://img.shields.io/badge/python--dotenv-1.2-ECD53F?style=for-the-badge&logo=dotenv&logoColor=black">
  <img alt="WatchGuardian" src="https://img.shields.io/badge/WatchGuardian-0.2-6E56CF?style=for-the-badge">
  <img alt="GitHub Actions" src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white">
</p>

---

## Como funciona

```
 arquivo ──► leitor ──► chunks ──► embeddings ──► Qdrant
         (texto     (400 chars,  (MiniLM        (cosseno)
         por página) overlap 60)  multilíngue)        │
                                                      ▼
 pergunta ──► embedding ──► busca por similaridade ──► trechos + arquivo + página
                                                              │
                                                              ▼
                                              reranking (opcional, cross-encoder)
                                                              │
                                                              ▼
                                   agente (Qwen 3B local) ──► resposta + score médio
```

1. **Upload:** o arquivo chega por `POST /documents/` (ou já está guardado em `/files`). Os tipos aceitos são `.pdf`, `.md`, `.csv` e `.txt`, escolhidos pela extensão do nome.
2. **Leitura e divisão:** no PDF, o `pypdf` extrai o texto de cada página; nos outros tipos, os bytes são lidos como texto UTF-8. O `RecursiveCharacterTextSplitter` do LangChain corta em trechos, guardando `file_name` e `created_at`, mais `page` quando o arquivo é PDF (md, csv e txt não têm página).
3. **Embedding:** o `sentence-transformers` (`paraphrase-multilingual-MiniLM-L12-v2`, 384 dimensões) transforma cada trecho em um vetor.
4. **Armazenamento:** os vetores vão para uma collection do Qdrant. Sem `url` no yaml, o Qdrant roda em disco (`src/data/db`); com `url`, usa um servidor.
5. **Busca:** a pergunta vira vetor e o Qdrant devolve os trechos mais próximos (`limit` e `score` configuráveis), com filtro opcional por arquivo e página.
6. **Reranking (opcional):** com `model.reranking` no yaml, um cross-encoder lê a pergunta junto de cada trecho, dá uma nota de relevância e reordena os trechos do mais para o menos relevante antes de enviá-los ao agente. Sem essa opção, a ordem é a da busca vetorial.
7. **Cache:** antes de buscar, a API procura a mesma pergunta no cache em disco (`src/data/.cache`). Se achar, devolve a resposta guardada na hora, sem passar pelo Qdrant nem pelo agente. Se não achar, faz todo o caminho e guarda o resultado por `cache.expires` segundos.
8. **Resposta:** o agente recebe os textos dos trechos e a pergunta e responde só com base neles. O comportamento dele está em [`src/agent/prompt.md`](src/agent/prompt.md). Sem `agent.base_url`, o modelo roda local com `transformers`; com `base_url`, usa qualquer servidor compatível com a API da OpenAI.

Toda requisição passa por um middleware que exige `Authorization: Bearer <api_key>` e aplica limite de requisições por IP e global (por minuto).

## Instalação

Requer Python 3.12 ou superior.

```bash
pip install ancor
```

Isso traz o servidor, o comando `ancor` e o cliente Python (`import ancor`). Na primeira execução, o modelo de embeddings é baixado do Hugging Face.

Para rodar o modelo do agente na própria máquina (sem `base_url` no yaml), instale também o extra `local`, que puxa `transformers` e `torch`:

```bash
pip install "ancor[local]"
```

Para mexer no código:

```bash
git clone https://github.com/BrayanDevZN/AncorRag.git
cd AncorRag
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Início rápido

**1. Suba um modelo para o agente.** O jeito mais simples é o [LM Studio](https://lmstudio.ai) (ou Ollama), que serve uma API compatível com a da OpenAI:

```bash
lms server start                          # LM Studio, porta 1234
lms load qwen2.5-vl-3b-instruct -y        # carrega o modelo
```

**2. Crie o `rag.yaml`** apontando para ele (veja todos os campos em [Configuração](#configuração)):

```yaml
database: {}
agent:
  base_url: http://localhost:1234/v1
  model_name: qwen2.5-vl-3b-instruct
config:
  api_key: minha-chave
```

**3. Suba a API:**

```bash
ancor --server http -d run
```

**4. Use pelo Python:**

```python
from ancor import AncorClient

client = AncorClient(url="http://localhost:8000", api_key="minha-chave")

client.add(path="manual.pdf")                     # lê o arquivo, divide em trechos e guarda no banco

resposta = client.query("quanto custa o café expresso?")
print(resposta["response"])                       # o que o agente respondeu
print(resposta["score"])                          # similaridade média dos trechos usados (0 a 1)
```

## Configuração

O servidor lê um yaml (por padrão `rag.yaml` na raiz, ou o caminho passado em `-f`). Só duas seções são obrigatórias: **`database`** e **`config`**, e dentro de `config` só o `api_key`. Todo o resto tem valor padrão.

### Yaml completo (com os padrões)

```yaml
env_file:                   # um ou mais .env (o primeiro tem prioridade)
  - .env

database:
  url:                      # vazio = Qdrant local em disco
  db_key:                   # api key do Qdrant (se usar servidor)
  docs:
    name: docs
    size: 384               # dimensão do vetor (deve bater com o modelo)
  memory:
    name: memory
    size: 384
  category:
    name: category
    size: 384

chunking:
  size: 400
  overlap: 60

search:
  limit: 3                  # quantos trechos devolver
  score: 0.4                # similaridade mínima
  field: and                # filtros file/page combinados com "and" ou "or"

model:
  embendings: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2   # embeddings
  reranking:                # vazio = sem reranking (ex.: cross-encoder/mmarco-mMiniLMv2-L12-H384-v1)

agent:
  model_name: Qwen/Qwen2.5-3B-Instruct
  max_tokens: 400
  base_url:                 # vazio = modelo local
  agent_api_key:            # chave do servidor do modelo, se precisar

config:
  api_key: "{API_KEY}"      # "{NOME}" é lido da variável de ambiente NOME
  host: 0.0.0.0
  port: 8000
  rate_limit: 100           # requisições por minuto, por IP
  global_rate_limit: 10000  # requisições por minuto, no total

cache:
  expires: 60               # segundos que cada resposta fica no cache
```

### Yaml mínimo

Este já funciona: Qdrant em disco, embeddings e agente locais, tudo no padrão.

```yaml
database: {}
config:
  api_key: dev-local-key
```

### Campo a campo

#### `env_file` (opcional)

Lista de arquivos `.env` a carregar. Aceita uma lista ou um único caminho (`env_file: .env`). Se um caminho não existir, o ancor para com erro. Sem `env_file`, ele procura um `.env` na pasta atual. A flag `--env_file` da CLI substitui esta lista.

Os `.env` são carregados **antes** de o yaml ser validado, então os `"{NOME}"` do yaml já enxergam as variáveis deles.

#### `database` (obrigatório)

Onde os vetores ficam guardados (Qdrant).

| Campo | Padrão | O que faz |
|---|---|---|
| `url` | vazio | Endereço de um servidor Qdrant (ex.: `http://localhost:6333`). **Vazio = Qdrant embutido, gravando em `src/data/db`**, sem precisar subir nada. Se vazio, lê a variável `url_db`. Aceita `"{NOME}"`. |
| `db_key` | vazio | API key do servidor Qdrant. Se vazio, lê a variável `db_key`. Não precisa no modo em disco. |
| `docs.name` | `docs` | Nome da collection dos documentos. Use nomes diferentes para separar bases. |
| `docs.size` | `384` | Dimensão dos vetores. **Tem que ser igual à dimensão do modelo de `model`.** |
| `memory.name` | `memory` | Nome da collection da memória (rota `/memory`). |
| `memory.size` | `384` | Dimensão dos vetores da memória. Também deve bater com `model`. |
| `category.name` | `category` | Nome da collection das categorias (rota `/category`). |
| `category.size` | `384` | Dimensão dos vetores das categorias. Também deve bater com `model`. |

#### `chunking`

Como o texto de cada página é cortado em trechos.

| Campo | Padrão | O que faz |
|---|---|---|
| `size` | `400` | Tamanho máximo de cada trecho, em caracteres. Trechos maiores dão mais contexto ao agente, mas deixam a busca menos precisa. |
| `overlap` | `60` | Quantos caracteres se repetem entre trechos vizinhos, para não cortar uma ideia ao meio. Deve ser menor que `size`. |

#### `search`

Como a busca responde a uma pergunta.

| Campo | Padrão | O que faz |
|---|---|---|
| `limit` | `3` | Máximo de trechos devolvidos (e entregues ao agente). |
| `score` | `0.4` | Similaridade mínima (cosseno, de 0 a 1). Trechos abaixo disso são descartados. Suba para respostas mais seguras, desça se a busca vier vazia. |
| `field` | `and` | Como combinar os filtros `?file=` e `?page=`: `and` exige os dois; `or` aceita qualquer um. Só aceita `and` ou `or`. |

#### `model`

Os modelos usados na busca, ambos ids do Hugging Face e baixados na primeira execução.

| Campo | Padrão | O que faz |
|---|---|---|
| `embendings` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Modelo de **embeddings** (384 dimensões, multilíngue). Lembre de casar com `database.docs.size`, `database.memory.size` e `database.category.size`. |
| `reranking` | vazio | Modelo **cross-encoder** que reordena os trechos por relevância antes de irem ao agente. Vazio = reranking desligado. Um bom ponto de partida em português é `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`. |

```yaml
model:
  embendings: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
  reranking: cross-encoder/mmarco-mMiniLMv2-L12-H384-v1
```

Com `reranking` ativo, as consultas de `/documents` e `/memory` passam a ordenar os trechos encontrados do mais para o menos relevante, e a rota `/embendings/reranking` fica disponível.

#### `agent`

O modelo de linguagem que lê os trechos e responde. Há dois modos, escolhidos por `base_url`:

**Modo local** (`base_url` vazio): o modelo de `model_name` é baixado do Hugging Face e roda na sua máquina com `transformers`. Não precisa de chave. O padrão é o `Qwen/Qwen2.5-3B-Instruct`.

```yaml
agent:
  model_name: Qwen/Qwen2.5-3B-Instruct
  max_tokens: 400
```

**Modo API** (`base_url` preenchido): usa qualquer servidor compatível com a API da OpenAI, como Ollama, vLLM, LM Studio ou a própria OpenAI. Nada é baixado.

```yaml
agent:
  base_url: http://localhost:11434/v1   # Ollama
  model_name: qwen2.5:3b                # nome do modelo NESSE servidor
  max_tokens: 400
```

```yaml
agent:
  base_url: https://api.openai.com/v1
  model_name: gpt-4o-mini
  agent_api_key: "{OPENAI_KEY}"
```

| Campo | Padrão | O que faz |
|---|---|---|
| `model_name` | `Qwen/Qwen2.5-3B-Instruct` | No modo local, id do Hugging Face. No modo API, nome do modelo como o servidor o conhece. |
| `max_tokens` | `400` | Tamanho máximo da resposta gerada. |
| `base_url` | vazio | Vazio = local. Se vazio, lê a variável `agent_base_url`. Aceita `"{NOME}"`. |
| `agent_api_key` | vazio | Chave do servidor, se ele exigir (servidores locais como o Ollama não exigem). Se vazio, lê a variável `agent_api_key`. Aceita `"{NOME}"`. |

O comportamento do agente (só responder com base nos trechos) está em [`src/agent/prompt.md`](src/agent/prompt.md).

#### `config` (obrigatório)

O servidor HTTP.

| Campo | Padrão | O que faz |
|---|---|---|
| `api_key` | **obrigatório** | Chave que os clientes mandam em `Authorization: Bearer <api_key>`. Aceita `"{NOME}"`. |
| `host` | `0.0.0.0` | Interface de escuta. Use `127.0.0.1` para aceitar só conexões da própria máquina. |
| `port` | `8000` | Porta. |
| `rate_limit` | `100` | Requisições por minuto por IP. |
| `global_rate_limit` | `10000` | Requisições por minuto somando todos os IPs. |

#### `cache`

Guarda as respostas das consultas em disco (`src/data/.cache`, com [DiskCache](https://grantjenks.com/docs/diskcache/)). Quando a mesma consulta chega de novo, a resposta sai do cache, sem recalcular embeddings nem chamar o agente.

| Campo | Padrão | O que faz |
|---|---|---|
| `expires` | `60` | Quantos segundos cada resposta fica guardada no cache. |

```yaml
cache:
  expires: 60
```

O que passa pelo cache:

| Rota | Chave |
|---|---|
| `GET /documents/` | pergunta + `file` + `page` |
| `GET /memory/` | IP de quem pergunta + pergunta + `instance` |
| `GET /category/` | texto classificado |
| `POST /embendings/` | lista de textos |
| `GET /embendings/` | `text` + `check_text` |
| `POST /embendings/reranking` | pergunta + trechos |

Na memória, o IP do usuário faz parte da chave, então cada cliente tem o seu próprio cache de respostas.

O cache é renovado sozinho quando os dados mudam: reenviar um arquivo que já está no banco, apagar um documento ou apagar uma memória limpa o cache, e apagar uma categoria remove a entrada dela.

### Variáveis de ambiente (`"{NOME}"`)

Um valor escrito como `"{NOME}"` (entre aspas, com chaves) é trocado pela variável de ambiente `NOME`. Se ela não existir, o ancor não sobe e avisa qual faltou. Isso mantém segredos fora do yaml:

```yaml
config:
  api_key: "{API_KEY}"
```

```bash
# .env
API_KEY=troque-por-uma-chave-forte
```

O `"{NOME}"` funciona em `database.url`, `config.api_key`, `agent.base_url` e `agent.agent_api_key`.

Além disso, quando estes campos estão vazios, o ancor procura estas variáveis (no ambiente ou nos `.env`):

| Campo vazio | Variável lida |
|---|---|
| `database.url` | `url_db` |
| `database.db_key` | `db_key` |
| `agent.base_url` | `agent_base_url` |
| `agent.agent_api_key` | `agent_api_key` |

### Exemplos prontos

**Tudo local** (nenhum serviço externo):

```yaml
database: {}
config:
  api_key: dev-local-key
  host: 127.0.0.1
```

**Qdrant em servidor + agente no Ollama**, com segredos no `.env`:

```yaml
env_file: .env

database:
  url: "{QDRANT_URL}"
  db_key: "{QDRANT_KEY}"      # ou deixe vazio e defina db_key no ambiente
  docs:
    name: manuais

agent:
  base_url: http://localhost:11434/v1
  model_name: qwen2.5:3b

config:
  api_key: "{API_KEY}"
  port: 9000
```

## Uso

### Linha de comando

```bash
ancor --server http run              # usa ./rag.yaml
ancor --server http -f outro.yaml run # yaml específico
ancor --server http --env_file .env run # carrega variáveis de um .env
ancor --server http -d run           # em segundo plano (sem arquivo de log)
```

| Flag | O que faz |
|---|---|
| `-f`, `--file` | Caminho do yaml. Sem ela, usa `rag.yaml` na raiz. |
| `--env_file` | Caminho do `.env`. Quando usada, substitui a lista `env_file` do yaml. |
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
| `DELETE` | `/files/{file}` | Apaga um arquivo e também os trechos dele no banco |
| `POST` | `/documents/` | Envia um arquivo (`.pdf`, `.md`, `.csv` ou `.txt`), divide e salva no banco |
| `POST` | `/documents/file/{filename}` | Salva no banco um arquivo que já está em `/files` |
| `DELETE` | `/documents/{filename}` | Apaga do banco os trechos de um arquivo (não apaga o arquivo de `/files`) |
| `GET` | `/documents/?file=&page=` | Pergunta aos documentos. O corpo é a pergunta, como texto JSON, e a resposta é `{"response": texto do agente, "score": média dos scores dos trechos}` |
| `POST` | `/memory/{instance}` | Guarda na memória um texto ou uma lista de textos, associados à `instance` (ex.: um usuário ou sessão). O corpo é o texto, ou a lista, em JSON |
| `GET` | `/memory/?instance=` | Pergunta à memória. O corpo é a pergunta, como texto JSON. Sem `instance`, busca em todas. A resposta é `{"response": texto do agente, "score": média dos scores}`, ou `"not found points"` (201) se nada passar do score mínimo |
| `DELETE` | `/memory/{instance}` | Apaga toda a memória daquela `instance` |
| `POST` | `/category/` | Registra uma categoria (texto) ou uma lista de categorias. O corpo é o texto, ou a lista, em JSON. Registrar de novo uma categoria com o mesmo nome a substitui |
| `GET` | `/category/` | Classifica um texto. O corpo é o texto, como JSON, e a resposta é `{"category": a mais próxima, "score": similaridade}`, ou `null` se nenhuma categoria passar do score mínimo |
| `GET` | `/category/names` | Lista o nome de todas as categorias registradas |
| `DELETE` | `/category/{category}` | Apaga uma categoria |
| `POST` | `/embendings/` | Gera os embeddings de uma lista de textos. O corpo é a lista, em JSON, e a resposta é `{texto: vetor}` (textos repetidos viram uma chave só) |
| `GET` | `/embendings/` | Compara dois textos. O corpo é `{"text": ..., "check_text": ...}` e a resposta é a similaridade de cosseno, um número perto de 1 quando são parecidos |
| `POST` | `/embendings/reranking` | Ordena trechos por relevância para uma pergunta (requer `model.reranking`). O corpo é `{"question": ..., "chunks": [...]}` e a resposta é a lista de pares `[trecho, nota]`, do mais para o menos relevante |

```bash
curl -H "Authorization: Bearer $API_KEY" -F "file=@manual.pdf" http://localhost:8000/documents/

curl -X GET -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '"quanto custa o café expresso?"' "http://localhost:8000/documents/?file=manual.pdf&page=2"

curl -X DELETE -H "Authorization: Bearer $API_KEY" http://localhost:8000/documents/manual.pdf

curl -X POST -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '["o usuário prefere café sem açúcar", "mora em Recife"]' http://localhost:8000/memory/user-1

curl -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '"como o usuário toma café?"' "http://localhost:8000/memory/?instance=user-1"

curl -X POST -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '["esportes: futebol, basquete, corrida", "culinaria: receitas, comida, tempero"]' http://localhost:8000/category/

curl -X GET -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '"o time venceu o campeonato"' http://localhost:8000/category/

curl -X POST -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '["cafeteria", "expresso"]' http://localhost:8000/embendings/

curl -X GET -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '{"text": "quanto custa o café?", "check_text": "qual o preço do expresso?"}' http://localhost:8000/embendings/

curl -X POST -H "Authorization: Bearer $API_KEY" -H "Content-Type: application/json" \
     -d '{"question": "quanto custa o café?", "chunks": ["o expresso custa R$ 6", "a loja abre às 8h"]}' http://localhost:8000/embendings/reranking
```

**Categorias.** A rota `/category` compara o texto com o *nome* de cada categoria (o embedding é feito sobre o nome), então um nome de uma palavra só costuma dar score baixo para frases longas. Prefira nomes descritivos, como `"esportes: futebol, basquete, corrida"`, e ajuste `search.score` se a resposta vier `null` com frequência. A collection é configurada em `database.category` (`name` e `size`).

As rotas de `/embendings` usam o mesmo modelo de embeddings do `model` no yaml (o que vai para o Qdrant), então os vetores e os scores são comparáveis com os da busca.

**Tipos de arquivo.** O tipo vem da extensão do nome: `.pdf`, `.md`, `.csv` e `.txt`. O PDF guarda o número da página em cada trecho (dá para filtrar com `page=`); os outros guardam só `file_name` e `created_at`, então filtre pela pergunta com `file=`. Os arquivos de texto são lidos como UTF-8. No download (`GET /files/{file}`), o `Content-Type` acompanha a extensão: `application/pdf`, `text/markdown`, `text/csv` ou `text/plain`.

Se a busca não achar nenhum trecho (por exemplo, `file` inexistente ou nada acima do `search.score`), a rota de pergunta responde `201` com o texto `"not found points"`, sem chamar o agente.

Toda resposta traz o header `X-Process-Time-Ms` com a latência no servidor, e cada requisição vira uma linha no log com método, rota, status, tempo e IP, por exemplo `GET /documents/ -> 200 in 2310 ms (from 127.0.0.1)`.

### Cliente Python

O pacote traz um cliente que já envia a api key em todas as chamadas. Importe com `import ancor`:

```python
from ancor import AncorClient, ClientAncorError

client = AncorClient(url="http://localhost:8000", api_key="minha-chave")

client.health()                                    # testa a conexão (tenta 3 vezes)

# Documentos (banco vetorial)
client.add(path="manual.pdf")                      # lê o arquivo e envia (.pdf, .md, .csv ou .txt)
client.add(name="manual.pdf", content=pdf_bytes)   # ou envia bytes brutos
client.add_from_storage("manual.pdf")              # salva no banco um arquivo já guardado em /files
client.delete_document("manual.pdf")               # apaga os trechos do arquivo no banco

dados = client.query("quanto custa o café expresso?", file="manual.pdf", page=2)
                                                   # {"response": "...", "score": 0.75}

# Embeddings
vetores = client.embendings(["cafeteria", "expresso"])   # {"cafeteria": [...384 floats], "expresso": [...]}
nota = client.similarity("quanto custa o café?", "qual o preço do expresso?")
                                                   # 0.7... (cosseno: perto de 1 = parecido)

# Memória (textos por instância, ex.: um usuário ou sessão)
client.add_memory("user-1", ["prefere café sem açúcar", "mora em Recife"])
client.query_memory("como o usuário toma café?", instance="user-1")
                                                   # {"response": "...", "score": 0.66}
client.delete_memory("user-1")                     # apaga a memória da instância

# Categorias
client.add_category(["esportes: futebol, basquete", "culinaria: receitas, comida"])
client.query_category("o time venceu o campeonato")   # {"category": "esportes: ...", "score": 0.39} ou None
client.category_names()                            # nomes de todas as categorias registradas
client.delete_category("culinaria: receitas, comida")

# Arquivos brutos
client.upload(path="manual.pdf")                   # guarda o arquivo no servidor
client.names()                                     # ["manual.pdf"]
client.download("manual.pdf")                      # bytes do arquivo
client.delete("manual.pdf")                        # apaga o arquivo e os trechos dele no banco
```

| Método | O que faz |
|---|---|
| `health()` | Testa a conexão com a API |
| `add(path=...)` / `add(name=, content=)` | Lê o arquivo (`.pdf`, `.md`, `.csv` ou `.txt`), divide e salva no banco |
| `add_from_storage(filename)` | Salva no banco um arquivo que já está em `/files` |
| `query(question, file=None, page=None, timeout=300)` | Pergunta aos documentos. `file` e `page` filtram a busca |
| `delete_document(filename)` | Apaga do banco os trechos de um arquivo |
| `embendings(texts)` | Gera os embeddings de uma lista de textos e devolve `{texto: vetor}` |
| `similarity(text, check_text)` | Similaridade de cosseno entre dois textos (`float`) |
| `add_memory(instance, content)` | Guarda um texto (ou lista de textos) na memória da `instance` |
| `query_memory(question, instance=None, timeout=300)` | Pergunta à memória. Sem `instance`, busca em todas |
| `delete_memory(instance)` | Apaga toda a memória da `instance` |
| `add_category(categorys)` | Registra uma categoria (texto) ou uma lista delas |
| `query_category(text)` | Devolve `{"category", "score"}` da categoria mais próxima, ou `None` se nenhuma passar do score mínimo |
| `category_names()` | Lista o nome das categorias registradas |
| `delete_category(category)` | Apaga uma categoria |
| `upload(path=...)` / `upload(name=, content=)` | Guarda o arquivo bruto no servidor |
| `names()` | Lista os arquivos guardados |
| `download(file, with_content=False)` | Baixa um arquivo |
| `delete(file)` | Apaga o arquivo e os trechos dele no banco |

Os métodos já devolvem o JSON da resposta pronto (`dict`, `list` ou `str`); só o `download` devolve `bytes`. O `query` e o `query_memory` esperam até 300 s por padrão (`timeout=`). Erros de rede, de uso e respostas HTTP 4xx/5xx viram `ClientAncorError`, com o status em `error.status_code` quando veio da API:

```python
try:
    client.query("pergunta")
except ClientAncorError as error:
    print(error)
```

## Estrutura

```
ancor/                # biblioteca pública: import ancor (AncorClient, ClientAncorError)
src/
├── main.py           # comando ancor
├── server.py         # monta o FastAPI (objetos, rotas, middleware, uvicorn)
├── schema.py         # modelo do yaml, com os valores padrão
├── config/           # leitura do yaml e do .env
├── database/         # Qdrant (conexão, inserção e busca) e cache em disco
├── agent/            # agente que responde (local ou API) e prompt.md
├── utils/            # leitura dos arquivos, chunks, embeddings e reranking
├── midlleware/       # api key, rate limit e latência
├── handles/          # rotas: /documents, /files, /memory, /category, /embendings, /health
└── client/           # cliente Python (um arquivo por rota)
tests/                # um arquivo por caso de uso + main.py
```

## Testes

Os testes chamam a API de verdade pelo cliente do próprio repositório (`src/client`), então não precisa instalar nem atualizar a lib publicada. O servidor precisa estar rodando em `http://127.0.0.1:8000` com a chave `dev-local-key` (a do `rag.yaml` de exemplo).

```bash
ancor --server http -d run           # sobe o servidor em segundo plano
python -m tests.main               # roda todos os arquivos de teste
python -m tests.main health files  # só os arquivos cujo nome contém essas palavras
python -m tests.main embend        # só os testes de embeddings e similaridade
```

Os testes de `delete` rodam por último.

Cada arquivo de teste abre com um cabeçalho, como `TESTES DE CATEGORY`, e cada teste mostra `▶ nome_do_teste` antes de rodar e `ok` depois, para saber de qual seção é cada saída.

Os testes de categoria (`tests/category.py`) registram 4 categorias (esportes, culinária, tecnologia e saúde), fazem 5 consultas por categoria comparando com a categoria esperada, e apagam as categorias no final, mesmo se algo falhar. Eles precisam de um `search.score` baixo, por isso o `rag.yaml` e o `test.yaml` de exemplo usam `score: 0.2` (o padrão do schema, sem yaml, é `0.4`). Para rodar a suíte com o `test.yaml`, suba o servidor com `ancor --server http -f test.yaml run`.

Cada teste imprime a resposta retornada. Se algum falhar, o erro é levantado e a execução para. Os arquivos `tests/sample.pdf` (3 páginas), `sample.csv`, `sample.md` e `sample.txt` são fictícios e usados nos testes.

## CI

O workflow [`build.yaml`](.github/workflows/build.yaml) roda a cada push e pull request na `main`: instala as dependências e o pacote, sobe o servidor com `ancor --server http -d run` e executa `python -m tests.main`.
