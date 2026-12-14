"Rota pra salvar os docs no banco"
from fastapi import APIRouter, HTTPException, File, UploadFile, Request, Body
from fastapi.responses import JSONResponse
from src.service.documents import DocumentsService

router = APIRouter(prefix="/documents",tags=["documents"])


@router.post("/")
async def upload(request:Request, file:UploadFile=File(...)):

    service = DocumentsService(
        request.app.state.docs,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    data = await file.read()
    result = service.upload(file.filename, data)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return {"status": result["status"]}


@router.post("/file/{filename}")
async def upload_file(filename:str, request:Request):

    service = DocumentsService(
        request.app.state.docs,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    result = service.upload_file(filename)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return {"status": result["status"]}


#Rota pra fazer query
@router.get("/")
async def query(request:Request, question:str = Body(), file:str|None=None, page:int|None=None):

    service = DocumentsService(
        request.app.state.docs,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    result = service.query(question, file, page)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    if result["status_code"] == 201:
        return JSONResponse(status_code=201, content=result["content"])

    return result["content"]


#Deleta os points
@router.delete("/{filename}")
async def delete(filename:str, request:Request):

    service = DocumentsService(
        request.app.state.docs,
        request.app.state.cache,
        request.app.state.instance_utils,
        request.app.state.instance_agent
    )

    result = service.delete(filename)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return {"status": result["status"]}
