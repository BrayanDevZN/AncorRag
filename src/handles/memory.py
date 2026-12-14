"Rotas de memory"
from fastapi import APIRouter, HTTPException, Request, Body
from fastapi.responses import JSONResponse
from src.service.memory import MemoryService


router = APIRouter(prefix="/memory", tags=["memory"])

@router.post("/{instance}")
async def insert(instance:str, request:Request, content:str|list[str]=Body()):

    service = MemoryService(
        request.app.state.memory,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    result = service.insert(instance, content)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return {"status": result["status"]}

@router.get("/")
async def query(request:Request, instance:str|None=None, question: str = Body()):

    service = MemoryService(
        request.app.state.memory,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    ip = request.client.host if request.client is not None else "unknown"
    result = service.query(question, ip, instance)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    if result["content"] == "not found points":
        return JSONResponse(status_code=201, content="not found points")

    return result["content"]


@router.delete("/{instance}")
async def delete(instance:str, request:Request):

    service = MemoryService(
        request.app.state.memory,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    result = service.delete(instance)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return {"status": result["status"]}
