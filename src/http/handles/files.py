"Rota pra salvar seus arquivos brutos"
from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse, Response
from src.service.files import FilesService

router = APIRouter(prefix="/files", tags=["files"])

@router.post("/")
async def upload(request:Request, file: UploadFile = File(...)):

    service = FilesService(request.app.state.docs)

    data = await file.read()
    result = service.upload(file.filename, data)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return {"status": result["status"]}

# pega os nomes dos arquivos
@router.get("/names")
async def names(request:Request) -> list[str]:

    service = FilesService(request.app.state.docs)

    result = service.names()

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return result["content"]

#Le o arqivo
@router.get("/{file}")
async def download(file:str, request:Request, with_content:str|None=None):

    service = FilesService(request.app.state.docs)

    result = service.download(file, with_content is not None)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    content = result["content"]

    if with_content is not None:

        return Response(content=content["data"], media_type=content["media"])

    return FileResponse(content["path"], media_type=content["media"], filename=content["path"].name)

#Deleta o documento
@router.delete("/{file}")
async def drop(file:str, request:Request):

    service = FilesService(request.app.state.docs)

    result = service.drop(file)

    if result["error"] is not None:
        raise HTTPException(
            status_code=result["status_code"],
            detail=str(result["error"])
        )

    return {"status": result["status"]}
