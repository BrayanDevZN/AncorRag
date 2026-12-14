"Serve pra criar as collections"
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from src.logs.logs import logger


class Collection:

    def __init__(self, client:QdrantClient, collection_name:str, size:int)-> None:

        self.client = client 
        self.name = collection_name
        self.size = size
        self._create_collection_()

    def _create_collection_(self) -> None:

        if not self.client.collection_exists(self.name):

            logger.info(f"Creating collection {self.name}...")

            self.client.create_collection(
                collection_name=self.name,
                vectors_config=VectorParams(
                    size=self.size,
                    distance=Distance.COSINE

                )
            )

            logger.success(f"Collection {self.name} created successfully")


        