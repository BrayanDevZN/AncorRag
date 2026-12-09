"Rotas de memory"
from fastapi import APIRouter, HTTPException, Request, Body
from fastapi.responses import JSONResponse
from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.agent.manage import AgentControl
from src.logs import logger
from pathlib import Path


router = APIRouter(prefix="/memory", tags=["memory"])

@router.post("/{instance}")
async def insert(instance:str, request:Request, content:str|list[str]=Body()):

    try:

        instance_db:QdrantOperation = request.app.state.memory
        instance_utils:ManageUtils = request.app.state.instance_utils
        vectors = []
        payloads = []

        if isinstance(content, list):

            for msg in content:

                payloads.append({"instance": instance, "text": msg})
                vectors.append(instance_utils.encode(text=msg))

        else:

            payloads.append({"instance": instance, "text": content})
            vectors.append(instance_utils.encode(text=content))

        points = instance_db.create_point(vector=vectors, payload=payloads)
        instance_db.insert_points(points=points)

        return {"status": True}


    except Exception as error:
        logger.error(f"insert: {error}")

        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

@router.get("/")
async def query(request:Request, instance:str|None=None, question: str = Body()):

    try:


        instance_db:QdrantOperation = request.app.state.memory
        instance_utils:ManageUtils = request.app.state.instance_utils 
        instance_agent:AgentControl= request.app.state.instance_agent       
        instance_cache:CacheDb = request.app.state.cache

        ip = request.client.host if request.client is not None else "unknown"
        name = f"memory:?ip:{ip}?question:{question}{f"?instance:{instance}" if instance is not None else ""}"
        data = instance_cache.get(key=name)

        if data is None:

            fields = [{"key": "instance", "value": instance}] if instance is not None else None

            vector = instance_utils.encode(text=question)
            query_result = instance_db.query(vector=vector, fields=fields)

            if not query_result.points:
                return JSONResponse(status_code=201, content="not found points")

            payload = [p.payload["text"] for p in query_result.points]
    
            if instance_utils.reranking is not None:
                payload = instance_utils.rank(question=question, chunks=payload)
                payload = [pl[0] for pl in payload]
                
            response = instance_agent.response(input=f"Query result: {payload} | question: {question}")
            scores = [q.score for q in query_result.points]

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


@router.delete("/{instance}")
async def delete(instance:str, request:Request):

    try:

        instance_db:QdrantOperation = request.app.state.memory
        instance_cache:CacheDb = request.app.state.cache
        instance_db.delete(key="instance", value=instance)
        instance_cache.clear()

        return {"status": True}

    except Exception as error:
        logger.error(f"delete: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


                


