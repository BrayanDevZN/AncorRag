"cria a classe de midlleware"
from ..count import CountThread
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
from src.logs.logs import logger
import time

class Midlleware(BaseHTTPMiddleware):

    def __init__(self, app,rate_limit:int, global_rate_limit:int, api_key:str,  dispatch = None):
        super().__init__(app, dispatch)

        self.count = CountThread(global_rate_limit=global_rate_limit, rate_limit=rate_limit)
        self.api_key = api_key

    #Loga a rota, o status e a latência, e devolve a latência no header X-Process-Time-Ms
    def _finish_(self, request:Request, response, start:float):

        ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{ms:.0f}"

        client = request.client.host if request.client else "unknown"
        message = f"{request.method} {request.url.path} -> {response.status_code} in {ms:.0f} ms (from {client})"

        if response.status_code >= 400:
            logger.warning(message)
        else:
            logger.info(message)

        return response

    async def dispatch(self, request:Request, call_next):

        start = time.perf_counter()

        if not "Authorization" in request.headers:
            return self._finish_(request, JSONResponse(
                status_code=402,
                content={"detail": "expeted Authorization header"}
            ), start)

        key = request.headers["Authorization"].replace("Bearer ", "")

        if key != self.api_key:
            return self._finish_(request, JSONResponse(
                status_code=404,
                content={"detail": "invalid api key"}
            ), start)

        result = await self.count.get_instance(instance=request.client.host)

        if result is not None:
            return self._finish_(request, JSONResponse(
                status_code=429,
                content={"detail": result}
            ), start)

        response = await call_next(request)

        return self._finish_(request, response, start)
