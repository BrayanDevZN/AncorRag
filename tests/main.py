"Roda todos os arquivos de teste (servidor local rodando: ancor run)"
import importlib
import sys
from pathlib import Path
from tests.common import banner, BOLD, GREEN, RESET

DIR = Path(__file__).resolve().parent


#Arquivos de apoio que não contêm testes
IGNORED = {"__init__", "common", "main"}


#Pega os arquivos de teste, todos os .py da pasta menos os de apoio (pode filtrar pelo nome: python -m tests.main files)
def get_files(filters: list[str]) -> list[str]:

    #Os testes de delete rodam por último, depois de todo o resto
    names = sorted((path.stem for path in DIR.glob("*.py") if path.stem not in IGNORED),
                   key=lambda name: ("delete" in name, name))

    if filters:
        names = [name for name in names if any(f in name for f in filters)]

    return names


#Se algum teste falhar, o erro é levantado e a execução para
def main() -> None:

    passed = 0

    for name in get_files(sys.argv[1:]):

        banner(name)
        module = importlib.import_module(f"tests.{name}")

        tests = [getattr(module, attr) for attr in dir(module)
                 if attr.startswith("test_") and callable(getattr(module, attr))]

        for test in tests:

            print(f"\n{BOLD}▶ {test.__name__}{RESET}")
            test()
            passed += 1
            print(f"{GREEN}ok{RESET}  {test.__name__}")

    print(f"\n{GREEN}{BOLD}{passed} passed{RESET}")


if __name__ == "__main__":
    main()
