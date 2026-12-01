"Encoda"
from src.logs import logger 
from sentence_transformers import SentenceTransformer
from src.exceptions import EncodeError
class Sentence:

    def __init__(self, model:str="sentence-transformers/all-MiniLM-L6-v2")->None:
        self.model = SentenceTransformer(model)

    def encode(self, text:str) -> list:

        try:
            logger.info("Creating vector...")
            response = self.model.encode(text).tolist()

            logger.success("Vector created!")
            return response
        except Exception as error:
            raise EncodeError(error)

    