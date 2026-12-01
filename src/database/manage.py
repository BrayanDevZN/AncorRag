from .connect import Client 
from qdrant_client.models import PointStruct, Filter,  MatchValue, FieldCondition, PointIdsList
from src.logs import logger
from src.exceptions import DatabaseError
import uuid
from typing import Literal
class QdrantManage(Client):
    def __init__(self, url:str|None = None, key:str|None = None, threshold:float=0.4,
                 limit:int=3, field:Literal["and", "or"]="and",
                 collection:str="rag_data", size:int=384)->None:

        super().__init__(url, key, collection, size)

       
        self.thres = threshold
        self.limit = limit
        self.field = field


    #Cria o objeto do point
    def create_point(self, vector:list[list]|list, payload:list[dict]|dict)->PointStruct|list[PointStruct]:

        if isinstance(vector, list[list]):
            points = []
            logger.info("Creating points...")

            for vec, pay in zip(vector, payload):

                point = PointStruct(
                    id=str(uuid.uuid5()),
                    vector=vec,
                    payload=pay
                )
                points.append(point)

            logger.success("Created points")

            return points


        return PointStruct(
            id=str(uuid.uuid5()),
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
    def query(self, vector:list, file:str|None=None, page:int|None=None) -> list:

        try: 

            logger.info("Creating query...")

            conds = []

            if file is not None:

                conds.append(FieldCondition(key="file", match=MatchValue(value=file)))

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


    def delete(self, id:str) -> None:

        logger.info("Droping point...")

        self.client.delete(
            collection_name=self.collection,
            points_selector=PointIdsList(points=[id])
        
        )

        logger.success("Droped point!")






    

        

        

    


    

