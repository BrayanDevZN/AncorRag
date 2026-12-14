"Roda os arquivos de teste do tipo escolhido (servidor rodando: ancor --server http|mcp run)"
import importlib
from enum import Enum
from pathlib import Path
from typing import Annotated

import typer

from tests.common import banner, BOLD, GREEN, RESET

DIR = Path(__file__).resolve().parent

app = typer.Typer(add_completion=False,
                  help="python -m tests.main http|mcp [filtros]")


#Tipo de servidor que os testes chamam (cada um tem a sua pasta)
class Server(str, Enum):

    http = "http"
    mcp = "mcp"


#Arquivos de apoio que não contêm testes
IGNORED = {"__init__", "client"}


#Pega os arquivos de teste da pasta do tipo, todos os .py menos os de apoio (pode filtrar pelo nome: python -m tests.main http files)
def get_files(server: Server, filters: list[str]) -> list[str]:

    #Os testes de delete rodam por último, depois de todo o resto
    names = sorted((path.stem for path in (DIR / server.value).glob("*.py") if path.stem not in IGNORED),
                   key=lambda name: ("delete" in name, name))

    if filters:
        names = [name for name in names if any(f in name for f in filters)]

    return names


#Se algum teste falhar, o erro é levantado e a execução para
@app.command()
def main(
    server: Annotated[Server, typer.Argument(case_sensitive=False, help="Tipo de servidor: http ou mcp.")],
    filters: Annotated[list[str] | None, typer.Argument(help="Só roda os arquivos com esse nome (ex: files).")] = None,
) -> None:

    passed = 0

    for name in get_files(server, filters or []):

        banner(f"{server.value} {name}")
        module = importlib.import_module(f"tests.{server.value}.{name}")

        tests = [getattr(module, attr) for attr in dir(module)
                 if attr.startswith("test_") and callable(getattr(module, attr))]

        for test in tests:

            print(f"\n{BOLD}▶ {test.__name__}{RESET}")
            test()
            passed += 1
            print(f"{GREEN}ok{RESET}  {test.__name__}")

    print(f"\n{GREEN}{BOLD}{passed} passed{RESET}")


if __name__ == "__main__":
    app()
