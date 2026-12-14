from fastapi import APIRouter, HTTPException, Body, Request
from src.service.embendings import EmbendingsService

router = APIRouter(prefix="/embendings", tags=["embendings"])

#Rota pra gerar embendings
@router.post("/")
async def generate(request:Request,contents: list = Body()):

    service = EmbendingsService(
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.generate(contents)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return result["content"]

#Rota pra comparar a similaridade
@router.get("/")
async def cos(request:Request, text:str = Body(), check_text:str = Body()):

    service = EmbendingsService(
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.cos(text, check_text)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return result["content"]

#Rota pra fazer reranking
@router.post("/reranking")
async def rank(request: Request, question:str = Body(), chunks:list[str] = Body()):

    service = EmbendingsService(
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.rank(question, chunks)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return result["content"]
