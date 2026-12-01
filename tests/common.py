"Itens compartilhados pelos testes (servidor local rodando: ancor run)"
import json
import sys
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


#Cores do terminal (somem se a saída não for um terminal)
_TTY = sys.stdout.isatty()
GREEN, RED, CYAN, DIM, BOLD, RESET = ("\033[32m", "\033[31m", "\033[36m", "\033[2m", "\033[1m", "\033[0m") if _TTY else ("",) * 6


#Printa o resultado retornado pelo cliente
#Se for a resposta de uma query, mostra o texto e o score
def show(response) -> None:

    status = response.status_code
    color = GREEN if status < 400 else RED

    print(f"\n  {BOLD}{response.request.method}{RESET} {response.url}  {color}{status}{RESET}")

    kind = response.headers.get("content-type", "")

    if "json" not in kind and "text" not in kind:
        print(f"  {DIM}<{len(response.content)} bytes>{RESET}")
        return

    try:
        data = response.json()
    except ValueError:
        data = response.text

    if isinstance(data, dict) and "response" in data:
        print(f"  {CYAN}resposta{RESET}  {data['response']}")

        if data.get("score") is not None:
            print(f"  {CYAN}score{RESET}    {data['score']:.4f}")

        return

    body = json.dumps(data, ensure_ascii=False) if not isinstance(data, str) else data

    if len(body) > 500:
        body = body[:500] + "..."

    print(f"  {DIM}{body}{RESET}")
