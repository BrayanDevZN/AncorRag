"cria a classe de midlleware"
from .count import CountThread
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse

class Midlleware(BaseHTTPMiddleware):

    def __init__(self, app,rate_limit:int, global_rate_limit:int, api_key:str,  dispatch = None):
        super().__init__(app, dispatch)

        self.count = CountThread(global_rate_limit=global_rate_limit, rate_limit=rate_limit)
        self.api_key = api_key

    async def dispatch(self, request:Request, call_next):

        if not "Authorization" in request.headers:
            return JSONResponse(
                status_code=402,
                content={"detail": "expeted Authorization header"}
            )

        key = request.headers["Authorization"].replace("Bearer ", "")

        if key != self.api_key:
            return JSONResponse(
                status_code=404,
                content={"detail": "invalid api key"}
        
            )

        result = await self.count.get_instance(instance=request.client.host)

        if result is not None:
            return JSONResponse(
                status_code=429,
                content={"detail": result}
            )


        return await call_next(request)

       

    

        
        