#Chama as tools do mcp
import asyncio
import base64
import re
import time
from pathlib import Path
from typing import Any
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport
from fastmcp.exceptions import ToolError
from src.exceptions import ClientAncorError
from src.logs.logs import logger


class Base:

    def __init__(self, url:str, api_key:str)-> None:

        #O mcp http responde em /mcp, então acrescenta se vier só o endereço do servidor
        url = url.rstrip("/")
        self.url = url if url.endswith("/mcp") else f"{url}/mcp"
        self.key = api_key


    #Chama a tool e devolve o resultado já convertido (dict, list, str, float...)
    #Os erros do servidor viram ClientAncorError, com o status_code quando a mensagem vem como "404: ..."
    def _call_(self, tool:str, arguments:dict|None=None, timeout:int=30) -> Any:

        try:
            logger.info(f"Calling tool {tool} in {self.url}...")

            result = asyncio.run(self._run_(tool=tool, arguments=arguments or {}, timeout=timeout))

        except ToolError as error:

            message = str(error)
            found = re.search(r"(\d{3}): ", message)

            raise ClientAncorError(message, status_code=int(found.group(1)) if found else None)

        except Exception as error:
            raise ClientAncorError(error)

        logger.success(f"Tool {tool} returned")

        return result


    #Abre a conexão (com a api key no header Authorization) e chama a tool
    async def _run_(self, tool:str, arguments:dict, timeout:int) -> Any:

        transport = StreamableHttpTransport(self.url, headers={"Authorization": f"Bearer {self.key}"})

        async with Client(transport, timeout=timeout) as client:

            result = await client.call_tool(tool, arguments)

        return result.data


    #Lê o arquivo: aceita os bytes brutos (content) ou o caminho (path)
    #Retorna (nome, bytes)
    def _file_(self, name:str|None, content:bytes|None, path:str|None) -> tuple[str, bytes]:

        if (content is None) == (path is None):
            raise ClientAncorError("send only one of content or path")

        if path is not None:

            file = Path(path)

            if not file.is_file():
                raise ClientAncorError(f"not found {path}")

            content = file.read_bytes()
            name = name if name is not None else file.name

        if name is None:
            raise ClientAncorError("name is required when sending content")

        return name, content


    #Bytes em base64, que é como as tools de upload recebem o arquivo
    def _encode_(self, content:bytes) -> str:

        return base64.b64encode(content).decode()


    #Testa a conexão com o mcp (não roda na inicialização)
    #Tenta de novo até 3 vezes se falhar
    def health(self) -> dict:

        attempts = 0

        while True:

            logger.info("Testing url connection...")

            try:
                data = self._call_(tool="health")
                logger.success("connection ok!")
                return data

            except ClientAncorError as exception:
                error = str(exception)

            if attempts == 3:
                raise ClientAncorError(f"Error: {error}")

            logger.warning("Connection error, connecting again")
            attempts += 1
            time.sleep(3)
