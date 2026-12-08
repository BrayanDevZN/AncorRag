"Cria o ranking das chunks"
from sentence_transformers import CrossEncoder
from src.exceptions import ReRankingError
from src.logs import logger
class Ranking:

    def __init__(self, model:str)-> None:

        self.model = CrossEncoder(model)

    def rank(self,question:str,  chunks: list[str]) -> list:

        try:

            logger.info("Creating ranking...")

            contents = [(question, chunk) for chunk in chunks]

            result = self.model.predict(contents)

            logger.success("Ranking generated successfully")

            return result 

        except Exception as error:
            raise ReRankingError(error)
        




     


    