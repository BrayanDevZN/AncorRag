"Inicia a aplicação"
from fastapi import FastAPI
from .midlleware import Midlleware
from .handles.route import get_handles
from src.agent.manage import AgentControl
from src.utils.manage import ManageUtils
from ..schema import SchemaYaml
from src.logs.logs import logger
import uvicorn 
import src.database.module as db
from .lifespan import lifespan
class Aplication:

    def __init__(self, schema:SchemaYaml)->None:

        self.schema = schema 
        self.app = FastAPI(lifespan=lifespan)


    #Cria os objetos
    def _instances_(self) -> None:

        logger.info("Creating objects...")

    
        database = self.schema.database
        search = self.schema.search
        instance_client = db.Client(url=database.url, key=database.db_key)
        client = instance_client.get_client()
        self.app.state.client = client
        docs = db.Collection(client=client, collection_name=database.docs.name, size=database.docs.size)

        instance_docs = db.QdrantOperation(client=client, collection=docs, threshold=search.score, limit=search.limit,
                                   field=search.field)

        memory = db.Collection(client=client, collection_name=database.memory.name, size=database.memory.size)
        instance_memory = db.QdrantOperation(client=client, collection=memory, threshold=search.score, limit=search.limit,
                                   field=search.field)

        category = db.Collection(client=client, collection_name=database.category.name, size=database.category.size)
        instance_category = db.QdrantOperation(client=client, collection=category, threshold=search.score, limit=search.limit,
                                   field=search.field)
        chunking = self.schema.chunking


        instance_utils = ManageUtils(model=self.schema.model.embendings, chunk_size=chunking.size, chunk_overlap=chunking.overlap,
                                     reranking_model=self.schema.model.reranking)

        instance_agent = AgentControl(model_name=self.schema.agent.model_name, max_tokens=self.schema.agent.max_tokens,
                                      base_url=self.schema.agent.base_url, api_key=self.schema.agent.agent_api_key) if self.schema.agent is not None else None

        instance_cache = db.CacheDb(expires=self.schema.cache.expires)

       

        self.app.state.memory = instance_memory
        self.app.state.docs = instance_docs
        self.app.state.category = instance_category
        self.app.state.instance_utils = instance_utils
        self.app.state.instance_agent = instance_agent
        self.app.state.cache = instance_cache

    

    #adiciona todas as rotas
    def _routes_(self) -> None:

        ROUTES = get_handles()

        for name, instance in ROUTES.items():

            logger.info(f"Creating route {name}...")
            self.app.include_router(instance)

    #Adiciona o midlleware
    def _midlleware_(self) -> None:

        logger.info("Creating midlleware...")

        self.app.add_middleware(
            middleware_class=Midlleware,
            rate_limit=self.schema.config.rate_limit,
            global_rate_limit=self.schema.config.global_rate_limit,
            api_key=self.schema.config.api_key
        )

    #Inicia o servidor
    def _start_(self) -> None:

        config = self.schema.config
        host = "localhost" if config.host in ("0.0.0.0", "::") else config.host

        logger.info("Starting server...")
        logger.success(f"Server running at http://{host}:{config.port}")
        uvicorn.run(app=self.app, port=config.port, host=config.host,
                    log_level="critical", access_log=False)

    #Executa todos metodos
    def run(self) -> None:
        self._instances_()
        self._routes_()
        self._midlleware_()
        self._start_()


    






  