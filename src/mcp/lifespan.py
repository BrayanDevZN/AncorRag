"Cria uma vez os objetos que as tools do mcp usam e guarda o estado"
from contextlib import asynccontextmanager
from fastmcp import FastMCP
from src.agent.manage import AgentControl
from src.utils.manage import ManageUtils
from src.schema import SchemaYaml
from src.logs.logs import logger
import src.database.module as db

state:dict = {"schema": None, "objects": None, "users": 0}


#Define o schema que será usado para criar os objetos (chamar antes de iniciar o servidor)
def set_schema(schema:SchemaYaml) -> None:

    state["schema"] = schema


#Cria os objetos (mesmos nomes do app.state da api http)
def _instances_(schema:SchemaYaml) -> dict:

    logger.info("Creating objects...")

    database = schema.database
    search = schema.search
    instance_client = db.Client(url=database.url, key=database.db_key)
    client = instance_client.get_client()

    docs = db.Collection(client=client, collection_name=database.docs.name, size=database.docs.size)

    instance_docs = db.QdrantOperation(client=client, collection=docs, threshold=search.score, limit=search.limit,
                               field=search.field)

    memory = db.Collection(client=client, collection_name=database.memory.name, size=database.memory.size)
    instance_memory = db.QdrantOperation(client=client, collection=memory, threshold=search.score, limit=search.limit,
                               field=search.field)

    category = db.Collection(client=client, collection_name=database.category.name, size=database.category.size)
    instance_category = db.QdrantOperation(client=client, collection=category, threshold=search.score, limit=search.limit,
                               field=search.field)
    chunking = schema.chunking

    instance_utils = ManageUtils(model=schema.model.embendings, chunk_size=chunking.size, chunk_overlap=chunking.overlap,
                                 reranking_model=schema.model.reranking)

    instance_agent = AgentControl(model_name=schema.agent.model_name, max_tokens=schema.agent.max_tokens,
                                  base_url=schema.agent.base_url, api_key=schema.agent.agent_api_key) if schema.agent is not None else None

    instance_cache = db.CacheDb(expires=schema.cache.expires)

    return {
        "client": client,
        "memory": instance_memory,
        "docs": instance_docs,
        "category": instance_category,
        "instance_utils": instance_utils,
        "instance_agent": instance_agent,
        "cache": instance_cache
    }


@asynccontextmanager
async def lifespan(server:FastMCP):

    if state["objects"] is None:

        if state["schema"] is None:
            raise RuntimeError("schema not set, call set_schema(schema) before starting the mcp server")

        state["objects"] = _instances_(state["schema"])

    state["users"] += 1

    try:

        yield state["objects"]

    finally:

        state["users"] -= 1

        if state["users"] == 0:

            state["objects"]["client"].close()
            state["objects"] = None

            logger.success("Stoped mcp!!")
