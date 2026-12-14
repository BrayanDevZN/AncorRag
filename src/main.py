"Comandos de cli"
from enum import Enum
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
from src.logs.logs import logger
from src.banner import show_banner
from src.http.app import Aplication

START_TIMEOUT = 120

app = typer.Typer(add_completion=False, no_args_is_help=True,
                  help="ancor --server http|mcp [-f YAML] [--env_file ENV] [-d] run")


#Tipo de servidor que o comando run inicia
class Server(str, Enum):

    http = "http"
    mcp = "mcp"


#Opções globais, ficam antes do comando: ancor --server http -f rag.yaml run
@app.callback()
def options(
    ctx: typer.Context,
    server: Annotated[Server, typer.Option(
        "--server", case_sensitive=False, help="Tipo de servidor: http (api) ou mcp.")],
    file: Annotated[str | None, typer.Option(
        "-f", "--file", help=f"Caminho do yaml. Se omitido, usa {DEFAULT_PATH} na raiz.")] = None,
    env_file: Annotated[str | None, typer.Option(
        "--env_file", help="Caminho do arquivo .env.")] = None,
    detach: Annotated[bool, typer.Option(
        "-d", "--detach", help="Roda em segundo plano (os logs vão para src/data/app.log).")] = False,
) -> None:

    ctx.obj = {"server": server, "file": file, "env_file": env_file, "detach": detach}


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
def detach(settings: Settings, file: str | None, env_file: str | None, server: Server) -> None:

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

    command = [sys.executable, "-m", "src.main", "--server", server.value]

    if file is not None:
        command += ["-f", file]

    if env_file is not None:
        command += ["--env_file", env_file]

    command.append("run")

    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               start_new_session=True)

    logger.info(f"Starting in background (pid {process.pid})...")

    deadline = time.monotonic() + START_TIMEOUT

    while time.monotonic() < deadline:

        if process.poll() is not None:
            logger.error(f"Server stopped on startup, run without -d to see the error")
            raise typer.Exit(code=1)

        try:
            requests.get(url, timeout=1)

        except requests.RequestException:
            time.sleep(1)
            continue

        logger.success(f"Server running at {url} (pid {process.pid})")
        logger.info(f"To stop: kill {process.pid}")
        return

    os.killpg(process.pid, signal.SIGTERM)
    logger.error(f"Server did not start in {START_TIMEOUT}s")
    raise typer.Exit(code=1)


@app.command()
def run(ctx: typer.Context) -> None:
    "Sobe o servidor (http ou mcp, conforme o --server)."

    server = ctx.obj["server"]
    file = ctx.obj["file"]
    env_file = ctx.obj["env_file"]

    settings = load_settings(file=file, env_file=env_file)

    config = settings.schema.config
    show_banner(server=server.value, host=config.host, port=config.port)

    logger.info(f"Using config {settings.path}")

    if ctx.obj["detach"]:
        detach(settings=settings, file=file, env_file=env_file, server=server)
        return

    if server is Server.mcp:

        #Import aqui para quem só usa http não precisar do fastmcp
        from src.mcp.app import McpApp

        McpApp(schema=settings.schema).run()
        return

    Aplication(schema=settings.schema).run()


if __name__ == "__main__":
    app()
