"Banner mostrado quando o servidor inicia"
import sys
from importlib.metadata import version, PackageNotFoundError

#Cores do terminal (somem se a saída não for um terminal)
_TTY = sys.stdout.isatty()
CYAN, DIM, BOLD, RESET = ("\033[36m", "\033[2m", "\033[1m", "\033[0m") if _TTY else ("",) * 4

LOGO = r"""
    _    _   _  ____ ___  ____
   / \  | \ | |/ ___/ _ \|  _ \
  / _ \ |  \| | |  | | | | |_) |
 / ___ \| |\  | |__| |_| |  _ <
/_/   \_\_| \_|\____\___/|_| \_\
"""


#Versão instalada do ancor (sem ela, quando roda direto do repositório)
def _version_() -> str:

    try:
        return version("ancor")

    except PackageNotFoundError:
        return "dev"


#Mostra o logo com a versão e o tipo de servidor
def show_banner(server:str, host:str, port:int) -> None:

    print(f"{CYAN}{BOLD}{LOGO}{RESET}")
    print(f"  {BOLD}RAG local{RESET} {DIM}v{_version_()}{RESET}")
    print(f"  {DIM}server{RESET} {server}  {DIM}at{RESET} {host}:{port}\n")
