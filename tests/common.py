"Itens compartilhados pelos testes (servidor local rodando: ancor run)"
from pathlib import Path
from src.client.manage import Manage

URL = "http://127.0.0.1:8000"
API_KEY = "dev-local-key"
SAMPLE = Path(__file__).resolve().parent / "sample.pdf"

client = Manage(url=URL, api_key=API_KEY)


#Roda os testes de um arquivo quando executado direto (python -m tests.nome)
def run(*tests) -> None:

    for test in tests:
        test()
        print(f"ok  {test.__name__}")


#Printa o resultado retornado pelo cliente
def show(response) -> None:

    kind = response.headers.get("content-type", "")

    if "json" in kind:
        body = response.text
    elif "text" in kind:
        body = response.text
    else:
        body = f"<{len(response.content)} bytes>"

    if len(body) > 500:
        body = body[:500] + "..."

    print(f"  {response.request.method} {response.url} -> {response.status_code}")
    print(f"  {body}")
