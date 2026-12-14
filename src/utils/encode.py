"Encoda"
from src.logs.logs import logger 
from sentence_transformers import SentenceTransformer
from sentence_transformers import util
from src.exceptions import EncodeError
class Sentence:

    def __init__(self, model:str)->None:
        self.model = SentenceTransformer(model)

    def encode(self, text:str) -> list:

        try:
            logger.info("Creating vector...")
            response = self.model.encode(text).tolist()

            logger.success("Vector created!")
            return response
        except Exception as error:
            raise EncodeError(error)

    def cos_sin(self, text:str, check_text:str) -> float:

        logger.info("Comparing texts...")
        text, check_text = self.model.encode([text, check_text], convert_to_tensor=True)
        return util.cos_sim(text, check_text).item()

    