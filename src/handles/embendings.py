from fastapi import APIRouter, HTTPException, Body, Request
from src.utils.manage import ManageUtils
from src.logs import logger

router = APIRouter(prefix="/embendings", tags=["embendings"])

#Rota pra gerar embendings
@router.post("/")
async def generate(request:Request,contents: list = Body()):

    try:

        vectors = {}
        instance_util:ManageUtils = request.app.state.instance_utils

        for content in contents:

            vectors[content] = instance_util.encode(text=content)


        return vectors
    except Exception as error:
        logger.error(f"generate: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )

#Rota pra comparar a similaridade
@router.get("/")
async def cos(request:Request, text:str = Body(), check_text:str = Body()):

    try:

        instance_util:ManageUtils = request.app.state.instance_utils
        result = instance_util.cos_sin(text=text, check_text=check_text)
        return result

    except Exception as error:
        logger.error(f"cos: {error}")
        raise HTTPException(
            status_code=501, 
            detail=str(error)
        )

#Rota pra fazer reranking
@router.post("/reranking")
async def rank(request: Request, question:str = Body(), chunks:list[str] = Body()):

    try:

        instance_util:ManageUtils = request.app.state.instance_utils

        if instance_util.reranking is None:

            raise HTTPException(
                status_code=409, 
                detail="Not exists reranking instance"
            )

        result = instance_util.rank(question=question, chunks=chunks)

        return result

    except Exception as error:

        logger.error(f"Error: {error}")
        raise HTTPException(
            status_code=501,
            detail=str(error)
        )


