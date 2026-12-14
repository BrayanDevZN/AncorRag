"Logger do ancor: um método por nível, mostrando de onde o log saiu (arquivo, linha e função)"
import atexit
import logging
import queue
import re
import sys
import threading
from datetime import datetime
from pathlib import Path
from .color import Color

#Raiz do projeto, para mostrar o caminho do arquivo sem o começo (src/service/files.py)
ROOT = Path(__file__).resolve().parent.parent.parent

#Onde o log é salvo (src/data/app.log). Quando passa de MAX_BYTES, vira app.log.1 e começa outro
LOG_FILE = ROOT / "src" / "data" / "app.log"
MAX_BYTES = 5 * 1024 * 1024

DEBUG, INFO, SUCCESS, WARNING, ERROR, CRITICAL = 10, 20, 25, 30, 40, 50

#Endereços (http://...) que ganham destaque dentro da mensagem
URL = re.compile(r"https?://[^\s,;)\]]+")


class Logger:

    def __init__(self, level:int=INFO, stream=None, file:Path|None=LOG_FILE)->None:

        self.level = level
        self.stream = stream if stream is not None else sys.stderr
        self.color = Color(enabled=self.stream.isatty() and Color().enabled)
        self.plain = Color(enabled=False)
        self.lock = threading.Lock()

        #nome, cor do nível (tag e seta) e cor da mensagem
        self.levels = {
            DEBUG: ("DEBUG", self.color.gray, self.color.gray),
            INFO: ("INFO", self.color.light_blue, self.color.white),
            SUCCESS: ("SUCCESS", self.color.light_green, self.color.green),
            WARNING: ("WARNING", self.color.light_yellow, self.color.yellow),
            ERROR: ("ERROR", self.color.light_red, self.color.red),
            CRITICAL: ("CRITICAL", self.color.on_red, self.color.light_red),
        }

        #O arquivo é escrito por outra thread: o logger só coloca a linha na fila e segue
        self.file = file
        self.queue:queue.SimpleQueue = queue.SimpleQueue()
        self.thread:threading.Thread|None = None

        if self.file is not None:
            self._start_()

    #Muda o nível mínimo (os de baixo dele não aparecem)
    def set_level(self, level:int) -> None:

        self.level = level

    #Abre o arquivo e inicia a thread que escreve nele
    def _start_(self) -> None:

        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            self.handle = open(self.file, "a", encoding="utf-8")

        except OSError as error:
            self.file = None
            self.stream.write(f"logs: could not open {LOG_FILE}, saving to file disabled ({error})\n")
            return

        self.thread = threading.Thread(target=self._write_, name="logs-writer", daemon=True)
        self.thread.start()

        #Antes do programa encerrar, escreve o que ainda estiver na fila
        atexit.register(self.close)

    #Thread de fundo: tira as linhas da fila e escreve no arquivo (None encerra)
    def _write_(self) -> None:

        while True:

            line = self.queue.get()

            if line is None:
                break

            try:
                self.handle.write(line + "\n")
                self.handle.flush()

                if self.handle.tell() >= MAX_BYTES:
                    self._rotate_()

            except OSError:
                pass

        self.handle.close()

    #Guarda o arquivo cheio como app.log.1 (apaga o anterior) e começa um novo
    def _rotate_(self) -> None:

        self.handle.close()
        self.file.replace(self.file.with_name(self.file.name + ".1"))
        self.handle = open(self.file, "a", encoding="utf-8")

    #Escreve o que falta e encerra a thread do arquivo
    def close(self) -> None:

        if self.thread is not None and self.thread.is_alive():

            self.queue.put(None)
            self.thread.join(timeout=2)

    #Arquivo, linha e função de quem chamou o logger, cada parte com a sua cor
    def _origin_(self, paint:Color, where:tuple) -> str:

        folder, name, line, function = where

        origin = (paint.dim(folder) if folder else "") + paint.bold(paint.light_cyan(name)) + paint.dim(":") + paint.light_yellow(line)

        if function != "<module>":
            origin += " " + paint.magenta(function)

        return origin

    #Onde o log foi chamado: (pasta, arquivo, linha, função)
    def _where_(self, depth:int) -> tuple:

        frame = sys._getframe(depth)
        file = Path(frame.f_code.co_filename).resolve()

        try:
            path = file.relative_to(ROOT)

        except ValueError:
            path = Path(file.name)

        folder = f"{path.parent}/" if str(path.parent) != "." else ""

        return folder, path.name, frame.f_lineno, frame.f_code.co_qualname

    #Destaca os endereços dentro da mensagem, o resto fica na cor do nível
    def _message_(self, paint:Color, message:object, text_color) -> str:

        text = str(message)

        if not paint.enabled:
            return text

        parts = []
        last = 0

        for found in URL.finditer(text):
            parts.append(text_color(text[last:found.start()]))
            parts.append(paint.underline(paint.light_cyan(found.group())))
            last = found.end()

        parts.append(text_color(text[last:]))

        return "".join(parts)

    #Monta a linha: [NIVEL] => data hora | arquivo:linha função | mensagem
    #paint decide se sai colorida (terminal) ou simples (arquivo)
    def _line_(self, paint:Color, level:int, now:datetime, where:tuple, message:object) -> str:

        name, level_color, text_color = self.levels[level]

        #No arquivo não tem cor: as funções de cor do nível viram a identidade
        if not paint.enabled:
            level_color = text_color = str

        date = paint.gray(f"{now:%Y-%m-%d}")
        time = paint.white(f"{now:%H:%M:%S}") + paint.gray(f".{now.microsecond // 1000:03d}")

        tag = paint.gray("[") + paint.bold(level_color(name)) + paint.gray("]")
        tag += " " * (len("[CRITICAL]") - len(name) - 2)
        arrow = level_color("=>")
        bar = paint.gray("|")

        return f"{tag} {arrow} {date} {time} {bar} {self._origin_(paint, where)} {bar} {self._message_(paint, message, text_color)}"

    #Escreve no terminal e manda a linha (sem cor) para a fila do arquivo
    def _log_(self, level:int, message:object) -> None:

        if level < self.level:
            return

        now = datetime.now()
        where = self._where_(depth=3)

        with self.lock:
            self.stream.write(self._line_(self.color, level, now, where, message) + "\n")
            self.stream.flush()

        if self.thread is not None:
            self.queue.put(self._line_(self.plain, level, now, where, message))

    def debug(self, message:object) -> None:
        self._log_(DEBUG, message)

    def info(self, message:object) -> None:
        self._log_(INFO, message)

    def success(self, message:object) -> None:
        self._log_(SUCCESS, message)

    def warning(self, message:object) -> None:
        self._log_(WARNING, message)

    def error(self, message:object) -> None:
        self._log_(ERROR, message)

    def critical(self, message:object) -> None:
        self._log_(CRITICAL, message)


logger = Logger()

#Deixa o logger raiz do Python em ERROR, então as bibliotecas (httpx, sentence_transformers,
#huggingface_hub, mcp...) só aparecem quando dão erro. Os logs do ancor não passam por ele
logging.getLogger().setLevel(logging.ERROR)
