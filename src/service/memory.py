from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.agent.manage import AgentControl
from src.logs.logs import logger


class MemoryService:

    def __init__(self, instance_operation:QdrantOperation, instance_cache:CacheDb, instance_utils:ManageUtils, instance_agent:AgentControl|None)->None:

        self.op = instance_operation
        self.cache = instance_cache
        self.utils = instance_utils
        self.agent = instance_agent

    #Insere na memoria
    def insert(self, instance:str, content:str|list[str]) -> dict:

        error_content = None

        try:

            vectors = []
            payloads = []

            if isinstance(content, list):

                for msg in content:

                    payloads.append({"instance": instance, "text": msg})
                    vectors.append(self.utils.encode(text=msg))

            else:

                payloads.append({"instance": instance, "text": content})
                vectors.append(self.utils.encode(text=content))

            points = self.op.create_point(vector=vectors, payload=payloads)
            self.op.insert_points(points=points)

            status = True

        except Exception as error:

            logger.error(f"insert: {error}")

            error_content = error
            status = False

        return {
            "status": status,
            "error": error_content
        }

    #Faz a query
    def query(self, question:str, ip:str="unknown", instance:str|None=None) -> dict:

        error_content = None

        try:

            name = f"memory:?ip:{ip}?question:{question}{f"?instance:{instance}" if instance is not None else ""}"
            content = self.cache.get(key=name)

            if content is None:

                fields = [{"key": "instance", "value": instance}] if instance is not None else None

                vector = self.utils.encode(text=question)
                query_result = self.op.query(vector=vector, fields=fields)

                if not query_result.points:
                    return {
                        "content": "not found points",
                        "error": None
                    }

                payload = [p.payload["text"] for p in query_result.points]

                if self.utils.reranking is not None:
                    payload = self.utils.rank(question=question, chunks=payload)
                    payload = [pl[0] for pl in payload]

                scores = [q.score for q in query_result.points]

                content = {
                    "score": sum(scores) / len(scores)
                }

                if self.agent is not None:
                    content["response"] = self.agent.response(input=f"Query result: {payload} | question: {question}")

                self.cache.set(key=name, value=content)

        except Exception as error:

            logger.error(f"query: {error}")

            content = None
            error_content = error

        return {
            "content": content,
            "error": error_content
        }

    #Deleta a memoria da instancia
    def delete(self, instance:str) -> dict:

        error_content = None

        try:

            self.op.delete(key="instance", value=instance)
            self.cache.clear()

            status = True

        except Exception as error:

            logger.error(f"delete: {error}")

            error_content = error
            status = False

        return {
            "status": status,
            "error": error_content
        }
