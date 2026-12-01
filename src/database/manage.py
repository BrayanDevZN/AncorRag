from .connect import Client 
from qdrant_client.models import PointStruct, Filter,  MatchValue, FieldCondition, FilterSelector
from src.logs import logger
from src.exceptions import DatabaseError
import uuid
from typing import Literal
class QdrantManage(Client):
    def __init__(self, url:str|None, key:str|None, threshold:float,
                 limit:int, field:Literal["and", "or"],
                 collection:str, size:int)->None:

        super().__init__(url, key, collection, size)

       
        self.thres = threshold
        self.limit = limit
        self.field = field


    #Cria o objeto do point
    def create_point(self, vector:list[list]|list, payload:list[dict]|dict)->PointStruct|list[PointStruct]:

        if vector and isinstance(vector[0], list):
            points = []
            logger.info("Creating points...")

            for vec, pay in zip(vector, payload):

                point = PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vec,
                    payload=pay
                )
                points.append(point)

            logger.success("Created points")

            return points


        return PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload=payload
        )

        

       
    #Insere os points
    def insert_points(self, points:PointStruct|list[PointStruct]) -> None:

        try:

           
                logger.info("Inserting points...")

                self.client.upsert(collection_name=self.collection, points=points)
           
                logger.success("Inserted points")

                

        except Exception as error:

            raise DatabaseError(error)

    #Cria a query
    def query(self, vector:list, file:str|None=None, page:int|None=None):

        try: 

            logger.info("Creating query...")

            conds = []

            if file is not None:

                conds.append(FieldCondition(key="file_name",match=MatchValue(value=file)))

            if page is not None:

                conds.append(FieldCondition(key="page", match=MatchValue(value=page)))


            options = {
                "and": Filter(must=conds),
                "or": Filter(should=conds)
            }

            filter = options[self.field] if conds else None 

            response = self.client.query_points(collection_name=self.collection, query=vector,
                                                limit=self.limit, query_filter=filter,
                                                score_threshold=self.thres)

            logger.success("Query generated")

            return response

        except Exception as error:
            raise DatabaseError(error)


    def delete(self, file_name:str) -> None:

        logger.info("Droping point...")

        self.client.delete(
            collection_name=self.collection,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(key="file_name", match=MatchValue(value=file_name))
                    ]
                )
            )
        
        )

        logger.success("Droped point!")






    

        

        

    


    

