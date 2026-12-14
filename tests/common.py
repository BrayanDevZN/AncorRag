"Itens compartilhados pelos testes (servidor local rodando: ancor run)"
import json
import sys
from pathlib import Path
from src.http.client.manage import AncorClient
from src.exceptions import ClientAncorError

URL = "http://127.0.0.1:8000"
API_KEY = "dev-local-key"
SAMPLE = Path(__file__).resolve().parent / "sample.pdf"
SAMPLE_CSV = Path(__file__).resolve().parent / "sample.csv"
SAMPLE_MD = Path(__file__).resolve().parent / "sample.md"
SAMPLE_TXT = Path(__file__).resolve().parent / "sample.txt"

client = AncorClient(url=URL, api_key=API_KEY)


#Cores do terminal (somem se a saída não for um terminal)
_TTY = sys.stdout.isatty()
GREEN, RED, CYAN, DIM, BOLD, RESET = ("\033[32m", "\033[31m", "\033[36m", "\033[2m", "\033[1m", "\033[0m") if _TTY else ("",) * 6


#Cabeçalho de uma seção de testes, ex: "documents_add" -> TESTES DE DOCUMENTS ADD
def banner(name: str) -> None:

    title = f"TESTES DE {name.replace('_', ' ').upper()}"
    line = "━" * (len(title) + 4)

    print(f"\n{CYAN}{BOLD}{line}\n  {title}\n{line}{RESET}")


#Roda os testes de um arquivo quando executado direto (python -m tests.nome)
def run(*tests) -> None:

    if tests:
        #Rodando direto (python -m tests.nome) o módulo vira __main__, então pega o nome pelo spec
        spec = tests[0].__globals__.get("__spec__")
        module = spec.name if spec else tests[0].__module__
        banner(module.removeprefix("tests."))

    for test in tests:
        print(f"\n{BOLD}▶ {test.__name__}{RESET}")
        test()
        print(f"{GREEN}ok{RESET}  {test.__name__}")


#Printa o que o cliente devolveu (já em JSON, ou bytes no download)
#Se for a resposta de uma query, mostra o texto e o score
def show(data) -> None:

    if isinstance(data, bytes):
        print(f"\n  {DIM}<{len(data)} bytes>{RESET}")
        return

    if isinstance(data, dict) and "response" in data:
        print(f"\n  {CYAN}resposta{RESET}  {data['response']}")

        if data.get("score") is not None:
            print(f"  {CYAN}score{RESET}    {data['score']:.4f}")

        return

    body = json.dumps(data, ensure_ascii=False) if not isinstance(data, str) else data

    if len(body) > 500:
        body = body[:500] + "..."

    print(f"\n  {GREEN}ok{RESET}  {DIM}{body}{RESET}")


#Garante que a chamada falha com ClientAncorError (erro http da api, ou uso errado)
def fails(call, *args, **kwargs) -> ClientAncorError:

    try:
        call(*args, **kwargs)
    except ClientAncorError as error:
        print(f"\n  {RED}error{RESET}  {DIM}{error}{RESET}")
        return error

    raise AssertionError("expected ClientAncorError")
