"Rota pra salvar seus arquivos brutos"
from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse, Response
from pathlib import Path 
from src.logs import logger
import io
import os
router = APIRouter(prefix="/files", tags=["files"])
BASE_DIR = Path(__file__).resolve().parent.parent / "data"

@router.post("/")
async def upload(file: UploadFile = File(...)):


    try:

        EXTENSIONS = [".pdf", ".csv", ".md", ".txt"]

        is_valid = False 
        for ext in EXTENSIONS:
            if str(file.filename).endswith(ext):
                is_valid = True 
                break 

        if not is_valid:
            raise HTTPException(
                status_code=409,
                detail="Invalid file"
            )

        logger.info(f"Uploading file {file.filename}...")


        path = BASE_DIR / file.filename
        data = await file.read()
        path.write_bytes(data)

        logger.success(f"Uploaded file {file.filename} successfully")
        return {"status": True}

    except Exception as error:
        logger.error(f"upload: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

# pega os nomes dos arquivos
@router.get("/names")
async def names() -> list[str]:

    try:
        return sorted(p.name for p in BASE_DIR.iterdir() if p.is_file())

    except Exception as error:
        logger.error(f"names: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

#Le o arqivo
@router.get("/{file}")
async def download(file:str, with_content:str|None=None):

    try:

        path = BASE_DIR / file

        if not os.path.exists(path):

            raise HTTPException(
                status_code=405,
                detail=f"{file} not found"
            )

        logger.info(f"Reading {file}...")

        medias = {
            ".pdf": "application/pdf",
            ".csv": "text/csv",
            ".md": "text/markdown",
            ".txt": "text/plain"
        }
        media = ""

      
        for ext in medias.keys():

            if ext in file:
                media = medias[ext]

        

        

        if with_content is not None:

            response = Response(content=path.read_bytes(), media_type=media)

        else:

            response = FileResponse(path, media_type=media, filename=path.name)

        logger.success(f"Readed file {file}")

        return response
    except Exception as error:
        logger.error(f"download: {error}")
        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )

#Deleta o documento
@router.delete("/{file}")
async def drop(file:str, request:Request):

    try:

        logger.info(f"droping {file}...")

        path = BASE_DIR / file 

        if not os.path.exists(path):
            raise HTTPException(
                status_code=405,
                detail=f"{file} not found"
            )

        os.remove(path)

        instance_db = request.app.state.docs
        instance_db.delete(key="file_name", value=file)

        logger.success(f"droped {file}")

        return {"status": True}

    except Exception as error:
        logger.error(f"drop: {error}")

        raise HTTPException(
            status_code=501,
            detail=str(error)
        )



            

        

        

        



