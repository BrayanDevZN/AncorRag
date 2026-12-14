"Rotas de category"
from fastapi import APIRouter, HTTPException, Request, Body
from src.service.category import CategoryService


router = APIRouter(prefix="/category", tags=["category"])


@router.post("/")
async def create_category(request: Request, categorys: str|list[str] = Body()):

    service = CategoryService(
        request.app.state.category,
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.create_category(categorys)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return {"status": result["status"]}


@router.get("/")
async def query(request:Request, text:str=Body()):

    service = CategoryService(
        request.app.state.category,
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.query(text)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return result["content"]


@router.get("/names")
async def get_names(request:Request):

    service = CategoryService(
        request.app.state.category,
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.get_names()

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return result["content"]


@router.delete("/{category}")
async def delete(category:str, request:Request):

    service = CategoryService(
        request.app.state.category,
        request.app.state.cache,
        request.app.state.instance_utils
    )

    result = service.delete(category)

    if result["error"] is not None:
        raise HTTPException(
            status_code=501,
            detail=str(result["error"])
        )

    return {"status": result["status"]}
