"Cria o client"
from src.logs import logger 
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from src.exceptions import ClientConnectError
from pathlib import Path
class Client:

    def __init__(self, url:str|None=None, key:str|None=None, collection:str="rag_data",
                 size:int=384)->None:

        self.url = url
        self.key = key
        self.BASE_DIR = Path(__file__).resolve().parent.parent / "data"
        self._get_client_()
        self.collection = collection
        self._create_collection_()
        self.size = size

    #Cria a coenxão
    def _get_client_(self) ->None:

        try:
            logger.info("Creating qdrant client...")

            self.client:QdrantClient= (QdrantClient(url=self.url, api_key=self.key) if self.url is not None 
                                    else QdrantClient(path=self.BASE_DIR / "db"))

            logger.success("Client created successfully")

        except Exception as error:

            raise ClientConnectError(error)


    #Cria a collection
    def _create_collection_(self) -> None:

        if not self.client.collection_exists(self.collection):

            logger.info("Creating collection...")

            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(
                    size=self.size,
                    distance=Distance.COSINE
                )
            )

    #Fecha a conexão
    def close(self) ->None:

        self.client.close()
        logger.success("closed database conection!")









    

        


        
            