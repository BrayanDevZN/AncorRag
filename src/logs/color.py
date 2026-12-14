"Cores do terminal: cada método devolve a string pintada (sem cor se o terminal não suportar)"
import os
import sys


class Color:

    RESET = "\033[0m"

    def __init__(self, enabled:bool|None=None)->None:

        #Sem terminal (log redirecionado para arquivo) ou com NO_COLOR, as strings voltam sem cor
        self.enabled = enabled if enabled is not None else (sys.stderr.isatty() and "NO_COLOR" not in os.environ)

    #Envolve o texto no código de cor
    def _paint_(self, code:str, text:object) -> str:

        if not self.enabled:
            return str(text)

        return f"{code}{text}{self.RESET}"

    #Cores simples
    def black(self, text:object) -> str:
        return self._paint_("\033[30m", text)

    def red(self, text:object) -> str:
        return self._paint_("\033[31m", text)

    def green(self, text:object) -> str:
        return self._paint_("\033[32m", text)

    def yellow(self, text:object) -> str:
        return self._paint_("\033[33m", text)

    def blue(self, text:object) -> str:
        return self._paint_("\033[34m", text)

    def magenta(self, text:object) -> str:
        return self._paint_("\033[35m", text)

    def cyan(self, text:object) -> str:
        return self._paint_("\033[36m", text)

    def white(self, text:object) -> str:
        return self._paint_("\033[37m", text)

    #Cores claras
    def gray(self, text:object) -> str:
        return self._paint_("\033[90m", text)

    def light_red(self, text:object) -> str:
        return self._paint_("\033[91m", text)

    def light_green(self, text:object) -> str:
        return self._paint_("\033[92m", text)

    def light_yellow(self, text:object) -> str:
        return self._paint_("\033[93m", text)

    def light_blue(self, text:object) -> str:
        return self._paint_("\033[94m", text)

    def light_magenta(self, text:object) -> str:
        return self._paint_("\033[95m", text)

    def light_cyan(self, text:object) -> str:
        return self._paint_("\033[96m", text)

    #Fundo colorido (texto branco em negrito por cima)
    def on_red(self, text:object) -> str:
        return self._paint_("\033[1;37;41m", text)

    #Estilos
    def bold(self, text:object) -> str:
        return self._paint_("\033[1m", text)

    def dim(self, text:object) -> str:
        return self._paint_("\033[2m", text)

    def italic(self, text:object) -> str:
        return self._paint_("\033[3m", text)

    def underline(self, text:object) -> str:
        return self._paint_("\033[4m", text)
