"Rotas de category"
from fastapi import APIRouter, HTTPException, File, UploadFile, Request, Body
from fastapi.responses import JSONResponse
from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.agent.manage import AgentControl
from src.logs import logger
from pathlib import Path


router = APIRouter(prefix="/category", tags=["category"])


@router.post("/")
async def create_category(request: Request, categorys: str|list[str] = Body()):

    try:

        instance_db:QdrantOperation = request.app.state.category
        instance_utils:ManageUtils = request.app.state.instance_utils

        if isinstance(categorys, list):
            vectors = []
            payloads = []

            for category in categorys:

                instance_db.delete(key="category", value=category)

                vectors.append(instance_utils.encode(category))
                payloads.append({"category": category})

            points = instance_db.create_point(payload=payloads, vector=vectors)

        else:
            instance_db.delete(key="category", value=categorys)

            vector = instance_utils.encode(categorys)

            points = instance_db.create_point(payload={"category": categorys}, vector=vector)

            
                  
        instance_db.insert_points(points=points)

        return {"status": True}

    except Exception as error:
        logger.error(f"create_category: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )



@router.get("/")
async def query(request:Request, text:str=Body()):

    try:


        instance_db:QdrantOperation = request.app.state.category
        instance_utils:ManageUtils = request.app.state.instance_utils
        instance_cache:CacheDb = request.app.state.cache

        name = f"category:{text}"

        data = instance_cache.get(key=name)

        if data is None:

            vector = instance_utils.encode(text=text)
            query = instance_db.query(vector=vector)
            payload = [q.payload["category"] for q in query.points]
            score = [q.score for q in query.points]

            data = {
                "category": payload[0],
                "score": score[0]
            } if payload else None

            instance_cache.set(key=name, value=data)




        return data 

    except Exception as error:
        logger.error(f"query: {error}")

        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )


@router.get("/names")
async def get_names(request:Request):

    try: 

        instance_db:QdrantOperation = request.app.state.category

        categorys = instance_db.scroll()

        return [c.payload["category"] for c in categorys]

    
    except Exception as error:
        logger.error(f"get_names: {error}")

        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )


@router.delete("/{category}")
async def delete(category:str, request:Request):

    try:

        instance_db:QdrantOperation = request.app.state.category
        instance_cache:CacheDb = request.app.state.cache

        instance_db.delete(key="category", value=category)
        instance_cache.delete(key=f"category:{category}")


        return {"status": True}

    except Exception as error:
        logger.error(f"delete: {error}")

        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )





 

            

        


