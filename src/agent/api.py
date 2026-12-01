"usa modelo de fronteira"
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


class ApiModel:

    def __init__(self, base_url: str, model_name: str, prompt: str, max_tokens: int,
                 api_key: str | None = None) -> None:

        model = ChatOpenAI(
            base_url=base_url,
            model=model_name,
            max_completion_tokens=max_tokens,
            api_key=api_key or "not-needed",
            temperature=0,
        )

        template = ChatPromptTemplate.from_messages([
            ("system", prompt),
            ("user", "{text}"),
        ])

        self.chain = template | model | StrOutputParser()

    def response(self, input: str) -> str:
        return self.chain.invoke({"text": input})