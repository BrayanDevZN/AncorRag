#Cria a requisição
from typing import Literal 
import requests
from typing import Any
from urllib.parse import quote
from src.exceptions import ClientAncorError
from src.logs.logs import logger
import time
import mimetypes
from pathlib import Path
class Base:

    def __init__(self, url:str, api_key:str)-> None:

        self.url = url
        self.key = api_key


    #Monta a url final: self.url + path (com {nome} trocado por params)
    def _url_(self, path:str|None, params:dict|None) -> str:

        if path is None:
            return self.url

        try:
            values = {key: quote(str(value), safe="") for key, value in (params or {}).items()}
            path = path.lstrip("/").format_map(values)

        except KeyError as error:
            raise ClientAncorError(f"missing param {error} for path {path}")

        return f"{self.url.rstrip('/')}/{path}"


  
    #Envia a requisição com a api key no header Authorization (Bearer)
    def _send(self, method:Literal["GET", "POST", "PUT", "PATCH", "DELETE"]="POST",
              body:dict|list|str|None=None, files:dict|None=None,
              path:str|None=None, query:dict|None=None, params:dict|None=None,
              timeout:int=30) -> Any:

        url = self._url_(path=path, params=params)
        headers = {"Authorization": f"Bearer {self.key}"}

        try:
            logger.info(f"Sending {method} request to {url}...")

            if files is not None:
                response = requests.request(method, url, headers=headers, params=query, data=body,
                                            files=files, timeout=timeout)
            else:
                response = requests.request(method, url, headers=headers, params=query, json=body,
                                            timeout=timeout)

        except requests.RequestException as error:
            raise ClientAncorError(error)

        if response.status_code >= 400:
            raise ClientAncorError(f"{response.status_code} from {url}: {self._detail_(response)}",
                                   status_code=response.status_code)

        logger.success(f"Response {response.status_code} from {url}")

        return self._data_(response)


    #Mensagem de erro da api (campo detail do FastAPI, ou o texto bruto)
    def _detail_(self, response:requests.Response) -> Any:

        try:
            return response.json().get("detail", response.text)
        except (ValueError, AttributeError):
            return response.text


    #JSON já convertido (dict, list, str...). Se a resposta não for JSON (ex: PDF), devolve os bytes
    def _data_(self, response:requests.Response) -> Any:

        if "json" in response.headers.get("content-type", ""):
            return response.json()

        return response.content


    #Lê o arquivo: aceita os bytes brutos (content) ou o caminho (path)
    #Retorna no formato do requests: {"file": (nome, bytes, tipo)}
    def _file_(self, name:str|None, content:bytes|None, path:str|None) -> dict:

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

        kind = mimetypes.guess_type(name)[0] or "application/octet-stream"

        return {"file": (name, content, kind)}


    #Testa a conexão com a api (não roda na inicialização)
    #Tenta de novo até 3 vezes se falhar
    def health(self) -> dict:

        attempts = 0

        while True:

            logger.info("Testing url connection...")

            try:
                data = self._send(path="health/", method="GET")
                logger.success("connection ok!")
                return data

            except ClientAncorError as exception:
                error = str(exception)

            if attempts == 3:
                raise ClientAncorError(f"Error: {error}")

            logger.warning("Connection error, connecting again")
            attempts += 1
            time.sleep(3)
