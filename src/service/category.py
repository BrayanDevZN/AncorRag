from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.logs.logs import logger


class CategoryService:

    def __init__(self, instance_operation:QdrantOperation, instance_cache:CacheDb, instance_utils:ManageUtils)->None:

        self.op = instance_operation
        self.cache = instance_cache
        self.utils = instance_utils

    #Cria a categoria
    def create_category(self, categorys: str|list[str]) -> dict:


        error_content = None


        try:

    
            if isinstance(categorys, list):
                vectors = []
                payloads = []

                for category in categorys:

                    self.op.delete(key="category", value=category)

                    vectors.append(self.utils.encode(category))
                    payloads.append({"category": category})

                points = self.op.create_point(payload=payloads, vector=vectors)

            else:
                self.op.delete(key="category", value=categorys)

                vector = self.utils.encode(categorys)

                points = self.op.create_point(payload={"category": categorys}, vector=vector)

                
                    
            self.op.insert_points(points=points)

            status = True

            

        except Exception as error:

            logger.error(f"create_category: {error}")

            error_content = error
            status =False

        return {
            "status": status,
            "error": error_content
        }

    #Faz a query
    def query(self, text:str) -> dict:

        error_content = None



        try:

          
            name = f"category:{text}"

            content = self.cache.get(key=name)

            if content is None:

                vector = self.utils.encode(text=text)
                query = self.op.query(vector=vector)
                payload = [q.payload["category"] for q in query.points]
                score = [q.score for q in query.points]

                content = {
                    "category": payload[0],
                    "score": score[0]
                } if payload else None

                self.cache.set(key=name, value=content)


        except Exception as error:

            logger.error(f"query: {error}")


            content = None 
            error_content = error 

        return {
            "content": content,
            "error": error_content
        }


    def get_names(self) -> list:

        error_content = None

        try:

            categorys = self.op.scroll()

            content =  [c.payload["category"] for c in categorys]

        except Exception as error:

            logger.error(f"get_names: {error}")

            error_content = error
            content = None 

        return {
            "content": content,
            "error": error_content
        }

    #Deleta a categoria
    def delete(self, category:str) -> dict:

        error_content = None

        try:

            self.op.delete(key="category", value=category)
            self.cache.delete(key=f"category:{category}")

            status = True

        except Exception as error:

            logger.error(f"delete: {error}")

            error_content = error
            status = False

        return {
            "status": status,
            "error": error_content
        }
