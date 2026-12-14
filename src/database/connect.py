"Cria o client"
from src.logs.logs import logger 
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from src.exceptions import ClientConnectError
from pathlib import Path
import time
class Client:

    def __init__(self, url:str|None, key:str|None)->None:

        self.url = url
        self.key = key
        self.BASE_DIR = Path(__file__).resolve().parent.parent / "data"

    #Testa a conexão
    def _test_(self) -> None:

        countdown = 0
        logger.info("Testing database connection...")

        while True:

            try:

                if self.client.collection_exists("test"):

                    self.client.create_collection(
                        collection_name="test",
                        vectors_config=VectorParams(size=3, distance=Distance.COSINE)
                    )
                self.client.delete_collection(collection_name="test")

                logger.success("connection ok!")
                break 

            except Exception as error:

                if countdown !=3:

                    logger.warning("error in connection, try connect again...")
                    countdown+=1
                    time.sleep(2)
                    continue 

                raise ClientConnectError(error)



    
    #Cria a coenxão
    def get_client(self) ->QdrantClient:

        try:
            logger.info("Creating qdrant client...")

            self.client:QdrantClient= (QdrantClient(url=self.url, api_key=self.key) if self.url is not None 
                                    else QdrantClient(path=self.BASE_DIR / "db"))

            self._test_()

            logger.success("Client created successfully")


            return self.client

        except Exception as error:

            raise ClientConnectError(error)



    #Fecha a conexão
    def close(self) ->None:

        self.client.close()
        logger.success("closed database conection!")

    #






    

        


        
            