"Junta os modulos"
from .chunk import Chunker, logger
from .encode import Sentence
from .rank import Ranking
class ManageUtils(Sentence):

    def __init__(self, model:str,
                 chunk_size:int, chunk_overlap:int, reranking_model:str|None=None)-> None:

        super().__init__(model=model)

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.reranking = Ranking(model=reranking_model) if reranking_model is not None else None

    def chunker(self, file_name:str, content:bytes) -> list:

        instance = Chunker(name=file_name, content=content, 
                           size=self.chunk_size, overlap=self.chunk_overlap)

        return instance.chunks

    def encode_chunks(self, content:list) -> list:

        logger.info("Encoding chunks...")

        texts = [t["content"] for t in content]
        data = self.model.encode(texts, batch_size=32).tolist()

        logger.success("Encoded chunks!")

        return data 

    def encode_content(self, file_name:str, content:bytes) -> list[list]:

        chunks = self.chunker(file_name=file_name, content=content)
        vectors = self.encode_chunks(content=chunks)
        return chunks, vectors

    def rank(self, question: str, chunks:list[str]) -> dict:

        result = self.reranking.rank(question=question, chunks=chunks) 
        
        content = [(chunk, result[number]) for number, chunk in enumerate(chunks)]
        

        return sorted(content, key=lambda item: item[1], reverse=True)
    
       
    


        

        


        