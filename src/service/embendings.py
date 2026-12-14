from src.utils.manage import ManageUtils
from src.database.module import CacheDb
from src.logs.logs import logger


class EmbendingsService:

    def __init__(self, instance_cache:CacheDb, instance_utils:ManageUtils)->None:

        self.cache = instance_cache
        self.utils = instance_utils

    #Gera os embendings
    def generate(self, contents:list) -> dict:

        error_content = None
        status_code = 200

        try:

            vectors = {}
            name = f"embendings:{str(contents)}"

            cache = self.cache.get(key=name)
            if cache is None:

                for content in contents:

                    vectors[content] = self.utils.encode(text=content)

                self.cache.set(key=name, value=vectors)

            else:
                vectors = cache

            content = vectors

        except Exception as error:

            logger.error(f"generate: {error}")

            error_content = error
            content = None
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }

    #Compara a similaridade
    def cos(self, text:str, check_text:str) -> dict:

        error_content = None
        status_code = 200

        try:

            name = f"embendings:?text:{text}?check_text:{check_text}"

            content = self.cache.get(key=name)
            if content is None:

                content = self.utils.cos_sin(text=text, check_text=check_text)
                self.cache.set(key=name, value=content)

        except Exception as error:

            logger.error(f"cos: {error}")

            error_content = error
            content = None
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }

    #Faz o reranking
    def rank(self, question:str, chunks:list[str]) -> dict:

        error_content = None
        status_code = 200

        try:

            if self.utils.reranking is None:
                return {
                    "content": None,
                    "error": "Not exists reranking instance",
                    "status_code": 409
                }

            name = f"embendings:?question:{question}?{chunks}"
            content = self.cache.get(key=name)

            if content is None:

                content = self.utils.rank(question=question, chunks=chunks)
                self.cache.set(key=name, value=content)

        except Exception as error:

            logger.error(f"Error: {error}")

            error_content = error
            content = None
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }
