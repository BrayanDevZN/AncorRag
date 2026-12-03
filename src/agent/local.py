"Roda o modelo lcoal"
from transformers import pipeline

class LocalModel:

    def __init__(self, model_name:str, prompt:str, max_tokens:int)-> None:

        self.model =  pipeline(
            "text-generation",
            model=model_name
        )
        self.prompt = prompt 
        self.tokens = max_tokens

    def response(self, input:str) -> str:

        template = [
            {"role": "system", "content": self.prompt},
            {"role": "user", "content": input}
                    
            ]

        response = self.model(template, max_new_tokens=self.tokens, do_sample=False)
        return response[0]["generated_text"][-1]["content"]

        
        