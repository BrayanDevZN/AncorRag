"cria a classe de midlleware do mcp"
from ..count import CountThread
from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.server.dependencies import get_http_request, get_http_headers
from src.logs.logs import logger
import time

class Midlleware(Middleware):

    def __init__(self, rate_limit:int, global_rate_limit:int, api_key:str):

        self.count = CountThread(global_rate_limit=global_rate_limit, rate_limit=rate_limit)
        self.api_key = api_key

    #Loga a tool, o status e a latência
    def _finish_(self, tool:str, status:int, start:float, client:str) -> None:

        ms = (time.perf_counter() - start) * 1000
        message = f"TOOL {tool} -> {status} in {ms:.0f} ms (from {client})"

        if status >= 400:
            logger.warning(message)
        else:
            logger.info(message)

    async def on_call_tool(self, context:MiddlewareContext, call_next):

        start = time.perf_counter()
        tool = context.message.name

        #Pelo http pega o ip e o header, pelo stdio (processo local) não existe request
        try:
            request = get_http_request()
            client = request.client.host if request.client else "unknown"
            is_http = True

        except RuntimeError:
            client = "local"
            is_http = False

        if is_http:

            headers = get_http_headers(include={"authorization"})

            if not "authorization" in headers:
                self._finish_(tool, 402, start, client)
                raise ToolError("402: expeted Authorization header")

            key = headers["authorization"].replace("Bearer ", "")

            if key != self.api_key:
                self._finish_(tool, 404, start, client)
                raise ToolError("404: invalid api key")

        result = await self.count.get_instance(instance=client)

        if result is not None:
            self._finish_(tool, 429, start, client)
            raise ToolError(f"429: {result}")

        try:
            response = await call_next(context)

        except Exception:
            self._finish_(tool, 501, start, client)
            raise

        self._finish_(tool, 200, start, client)

        return response
