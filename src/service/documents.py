from pathlib import Path
from src.utils.manage import ManageUtils
from src.database.module import QdrantOperation, CacheDb
from src.agent.manage import AgentControl
from src.logs.logs import logger
import os

BASE_DIR = Path(__file__).resolve().parent.parent / "data"


class DocumentsService:

    def __init__(self, instance_operation:QdrantOperation, instance_cache:CacheDb, instance_utils:ManageUtils, instance_agent:AgentControl|None)->None:

        self.op = instance_operation
        self.cache = instance_cache
        self.utils = instance_utils
        self.agent = instance_agent

    #Salva o documento no banco
    def upload(self, filename:str, data:bytes) -> dict:

        error_content = None
        status_code = 200

        try:

            EXTENSIONS = [".pdf", ".csv", ".md", ".txt"]

            is_valid = False
            for ext in EXTENSIONS:
                if str(filename).endswith(ext):
                    is_valid = True
                    break

            if not is_valid:
                return {
                    "status": False,
                    "error": "Invalid file",
                    "status_code": 409
                }

            logger.info(f"Uploading {filename} to database...")

            if self.op.exists(key="file_name", value=filename):
                self.cache.clear()

            content, vectors = self.utils.encode_content(file_name=filename, content=data)

            points = self.op.create_point(vector=vectors, payload=content)

            self.op.insert_points(points=points)

            logger.success(f"{filename} uploaded successfully")

            status = True

        except Exception as error:

            logger.error(f"upload: {error}")

            error_content = error
            status = False
            status_code = 501

        return {
            "status": status,
            "error": error_content,
            "status_code": status_code
        }

    #Salva no banco um arquivo que ja esta no storage
    def upload_file(self, filename:str) -> dict:

        error_content = None
        status_code = 200

        try:

            logger.info(f"Uploading {filename} to database...")

            path = BASE_DIR / filename
            if not os.path.exists(path):
                return {
                    "status": False,
                    "error": f"{filename} not exists",
                    "status_code": 405
                }

            if self.op.exists(key="file_name", value=filename):
                self.cache.clear()

            with open(path, "rb") as f:

                data = f.read()

            content, vectors = self.utils.encode_content(file_name=filename, content=data)

            points = self.op.create_point(vector=vectors, payload=content)

            self.op.insert_points(points=points)

            logger.success(f"{filename} uploaded successfully")

            status = True

        except Exception as error:

            logger.error(f"upload_file: {error}")

            error_content = error
            status = False
            status_code = 501

        return {
            "status": status,
            "error": error_content,
            "status_code": status_code
        }

    #Faz a query
    def query(self, question:str, file:str|None=None, page:int|None=None) -> dict:

        error_content = None
        status_code = 200

        try:

            name=f"category:?question:{question}{f"?file:{file}" if file is not None else ""}{f"?page:{page}" if page is not None else ""}"
            content = self.cache.get(key=name)
            if content is None:

                vector = self.utils.encode(text=question)

                conds = []
                if file is not None:
                    conds.append({"key": "file_name", "value": file})

                if page is not None:
                    conds.append({"key": "page", "value": page})

                query = self.op.query(vector=vector, fields=conds if conds else None)

                if not query.points:
                    return {
                        "content": "not found points",
                        "error": None,
                        "status_code": 201
                    }

                payload = [p.payload["content"] for p in query.points]
                if self.utils.reranking is not None:
                    payload = self.utils.rank(question=question, chunks=payload)
                    payload = [pl[0] for pl in payload]

                scores = [q.score for q in query.points]

                content = {
                    "score": sum(scores) / len(scores)
                }

                if self.agent is not None:
                    response_format = f"Query result: {payload} | question: {question}"
                    content["response"] = self.agent.response(response_format)

                self.cache.set(key=name, value=content)

        except Exception as error:

            logger.error(f"query: {error}")

            content = None
            error_content = error
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }

    #Deleta os points
    def delete(self, filename:str) -> dict:

        error_content = None
        status_code = 200

        try:

            self.op.delete(key="file_name", value=filename)
            self.cache.clear()

            status = True

        except Exception as error:

            logger.error(f"delete: {error}")

            error_content = error
            status = False
            status_code = 501

        return {
            "status": status,
            "error": error_content,
            "status_code": status_code
        }
