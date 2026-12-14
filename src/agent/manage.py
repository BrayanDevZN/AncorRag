"Decide qual vai usar"
from src.logs.logs import logger 
from .api import ApiModel
from .local import LocalModel 
from .file import PROMPT
from src.exceptions import AgentError
class AgentControl:

    def __init__(self,model_name: str,  max_tokens: int, base_url: str|None=None, 
                 api_key: str | None = None)-> None:

        self.model = model_name
        self.tokens = max_tokens
        self.base_url = base_url
        self.key = api_key 
        self._get_instance_()


    #Decide se vai rodar local ou não
    def _get_instance_(self) -> None:

        if self.base_url is None:

            self.instance = LocalModel(model_name=self.model, max_tokens=self.tokens,
                                       prompt=PROMPT)

        else:

            self.instance = ApiModel(
                model_name=self.model, max_tokens=self.tokens,prompt=PROMPT,
                api_key=self.key,base_url=self.base_url)

    #Gera a resposta
    def response(self, input:str) -> str:

        try:

            logger.info(f"Generating response of model {self.model}...")
            response = self.instance.response(input=input)
            logger.success("Generated response successfully")
            return response

        except Exception as error:
            raise AgentError(error)