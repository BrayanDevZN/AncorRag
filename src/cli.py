"Comandos de cli"
from typing import Annotated
import os
import signal
import socket
import subprocess
import sys
import time

import requests
import typer
from pydantic import ValidationError

from src.config.settings import Settings, DEFAULT_PATH
from src.logs import logger
from src.server import Aplication

LOG_FILE = "ancor.log"
START_TIMEOUT = 120

app = typer.Typer(add_completion=False, no_args_is_help=True,
                  help="ancor [-f YAML] [--env_file ENV] [-d] run")


#Opções globais, ficam antes do comando: ancor -f rag.yaml run
@app.callback()
def options(
    ctx: typer.Context,
    file: Annotated[str | None, typer.Option(
        "-f", "--file", help=f"Caminho do yaml. Se omitido, usa {DEFAULT_PATH} na raiz.")] = None,
    env_file: Annotated[str | None, typer.Option(
        "--env_file", help="Caminho do arquivo .env.")] = None,
    detach: Annotated[bool, typer.Option(
        "-d", "--detach", help=f"Roda em segundo plano (logs em {LOG_FILE}).")] = False,
) -> None:

    ctx.obj = {"file": file, "env_file": env_file, "detach": detach}


#Lê e valida a configuração
def load_settings(file: str | None, env_file: str | None) -> Settings:

    try:
        return Settings(path=file, env_file=env_file)

    except FileNotFoundError as error:
        logger.error(str(error))
        raise typer.Exit(code=1)

    except ValidationError as error:
        logger.error(f"invalid {file or DEFAULT_PATH}: {error}")
        raise typer.Exit(code=1)


#Sobe o servidor em outro processo, desanexado do terminal
def detach(settings: Settings, file: str | None, env_file: str | None) -> None:

    config = settings.schema.config
    host = "localhost" if config.host in ("0.0.0.0", "::") else config.host
    url = f"http://{host}:{config.port}"

    #Se já tem algo na porta, o check de "pronto" confundiria com o servidor antigo
    try:
        socket.create_connection((host, config.port), timeout=1).close()

    except OSError:
        pass

    else:
        logger.error(f"{url} is already in use, is ancor already running?")
        raise typer.Exit(code=1)

    command = [sys.executable, "-m", "src.cli"]

    if file is not None:
        command += ["-f", file]

    if env_file is not None:
        command += ["--env_file", env_file]

    command.append("run")

    log = open(LOG_FILE, "ab")

    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                               start_new_session=True)
    log.close()

    logger.info(f"Starting in background (pid {process.pid})...")

    deadline = time.monotonic() + START_TIMEOUT

    while time.monotonic() < deadline:

        if process.poll() is not None:
            logger.error(f"Server stopped on startup, see {LOG_FILE}")
            raise typer.Exit(code=1)

        try:
            requests.get(url, timeout=1)

        except requests.RequestException:
            time.sleep(1)
            continue

        logger.success(f"Server running at {url} (pid {process.pid}, logs in {LOG_FILE})")
        logger.info(f"To stop: kill {process.pid}")
        return

    os.killpg(process.pid, signal.SIGTERM)
    logger.error(f"Server did not start in {START_TIMEOUT}s, see {LOG_FILE}")
    raise typer.Exit(code=1)


@app.command()
def run(ctx: typer.Context) -> None:
    "Sobe a api."

    file = ctx.obj["file"]
    env_file = ctx.obj["env_file"]

    settings = load_settings(file=file, env_file=env_file)

    logger.info(f"Using config {settings.path}")

    if ctx.obj["detach"]:
        detach(settings=settings, file=file, env_file=env_file)
        return

    Aplication(schema=settings.schema).run()


if __name__ == "__main__":
    app()
