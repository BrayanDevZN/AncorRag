"Rota pra salvar os docs no banco"
from fastapi import APIRouter, HTTPException, File, UploadFile, Request, Body
from fastapi.responses import JSONResponse
from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.agent.manage import AgentControl
from src.logs import logger
from pathlib import Path
import os
BASE_DIR = Path(__file__).resolve().parent.parent / "data"
router = APIRouter(prefix="/documents",tags=["documents"])


@router.post("/")
async def upload(request:Request, file:UploadFile=File(...)):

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

        logger.info(f"Uploading {file.filename} to database...")


        instance_db:QdrantOperation = request.app.state.docs
        instance_util:ManageUtils = request.app.state.instance_utils
        instance_cache: CacheDb = request.app.state.cache
        if instance_db.exists(key="file_name", value=file.filename):
            instance_cache.clear()

        content = await file.read()
        content, vectors = instance_util.encode_content(file_name=file.filename, content=content)

        points = instance_db.create_point(vector=vectors, payload=content)

        instance_db.insert_points(points=points)

        logger.success(f"{file.filename} uploaded successfully")

        

        return {"status": True}

    except Exception as error:
        logger.error(f"upload: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


@router.post("/file/{filename}")
async def upload_file(filename:str, request:Request):

    try:

        logger.info(f"Uploading {filename} to database...")


        instance_db:QdrantOperation = request.app.state.docs
        instance_util:ManageUtils = request.app.state.instance_utils


        

        path = BASE_DIR / filename
        if not os.path.exists(path):
            raise HTTPException(
                status_code=405,
                detail=f"{filename} not exists"
            )

        instance_cache: CacheDb = request.app.state.cache
        if instance_db.exists(key="file_name", value=filename):
            instance_cache.clear()

        
        with open(path, "rb") as f:

            content = f.read()

        
        content, vectors = instance_util.encode_content(file_name=filename, content=content)

        points = instance_db.create_point(vector=vectors, payload=content)

        instance_db.insert_points(points=points)

        logger.success(f"{filename} uploaded successfully")

        return {"status": True}

    except Exception as error:
        logger.error(f"upload_file: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


#Rota pra fazer query
@router.get("/")
async def query(request:Request, question:str = Body(), file:str|None=None, page:int|None=None):

    try:


        instance_db:QdrantOperation = request.app.state.docs
        instance_util:ManageUtils = request.app.state.instance_utils
        instance_agent:AgentControl = request.app.state.instance_agent
        instance_cache: CacheDb = request.app.state.cache

        name=f"category:?question:{question}{f"?file:{file}" if file is not None else ""}{f"?page:{page}" if page is not None else ""}"
        cache = instance_cache.get(key=name)
        if cache is None:

            vector = instance_util.encode(text=question)

            conds = []
            if file is not None:
                conds.append({"key": "file_name", "value": file})


            if page is not None:
                conds.append({"key": "page", "value": page})


            query = instance_db.query(vector=vector, fields=conds if conds else None)

            if not query.points:
                return JSONResponse(status_code=201, content="not found points")
            
            payload = [p.payload["content"] for p in query.points]
            if instance_util.reranking is not None:
                payload = instance_util.rank(question=question, chunks=payload)
                payload = [pl[0] for pl in payload]
                
            scores = [q.score for q in query.points]
            response_format = f"Query result: {payload} | question: {question}"
            response = instance_agent.response(response_format)

            
            
            data = {
                "response": response,
                "score": sum(scores) / len(scores)
            }

            instance_cache.set(key=name, value=data)
            

        return data

    except Exception as error:
        logger.error(f"query: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


#Deleta os points
@router.delete("/{filename}")
async def delete(filename:str, request:Request):

    try:

        instance_db:QdrantOperation = request.app.state.docs
        instance_cache: CacheDb = request.app.state.cache
        instance_db.delete(key="file_name", value=filename)
        instance_cache.clear()

        return {"status": True}

    except Exception as error:
        logger.error(f"delete: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

