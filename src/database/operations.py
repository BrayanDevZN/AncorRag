from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Filter,  MatchValue, FieldCondition, FilterSelector
from src.logs.logs import logger
from src.exceptions import DatabaseError
import uuid
from typing import Literal
from .migrate import Collection
class QdrantOperation:
    def __init__(self,client:QdrantClient, threshold:float,
                 limit:int, field:Literal["and", "or"], collection:Collection)->None:

        instance = collection
        self.collection = instance.name 
        self.client = client

  
       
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
    def query(self, vector:list, fields:list[dict]|None=None):

        try: 

            logger.info("Creating query...")

            conds = []
            if fields is not None:
                for field in fields:
                    conds.append(FieldCondition(key=field["key"],match=MatchValue(value=field["value"])))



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


    #Pega todos os points (sem limite), paginando com scroll
    def scroll(self, fields:list[dict]|None=None, with_vectors:bool=False, batch_size:int=256) -> list:

        try:

            logger.info("Scrolling points...")

            conds = [FieldCondition(key=f["key"], match=MatchValue(value=f["value"]))
                     for f in (fields or [])]

            filter = None
            if conds:
                filter = Filter(must=conds) if self.field == "and" else Filter(should=conds)

            points = []
            offset = None

            while True:
                batch, offset = self.client.scroll(collection_name=self.collection,
                                                   scroll_filter=filter,
                                                   limit=batch_size,
                                                   offset=offset,
                                                   with_payload=True,
                                                   with_vectors=with_vectors)
                points.extend(batch)

                if offset is None:
                    break

            logger.success(f"Scrolled {len(points)} points")

            return points

        except Exception as error:
            raise DatabaseError(error)


    def delete(self, key:str, value:str) -> None:

        logger.info("Droping point...")

        self.client.delete(
            collection_name=self.collection,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(key=key, match=MatchValue(value=value))
                    ]
                )
            )
        
        )

        logger.success("Droped point!")


    def exists(self,key:str, value:str) -> bool:

        result = self.client.scroll(
            collection_name=self.collection,
            scroll_filter=Filter(must=FieldCondition(
                key=key, match=MatchValue(value=value)
            ))
        )

        return True if result else False






    

        

        

    


    

