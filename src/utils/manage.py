"Junta os modulos"
from .chunk import Chunker, logger
from .encode import Sentence

class ManageUtils(Sentence):

    def __init__(self, model:str="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                 chunk_size:int=400, chunk_overlap:int=60)-> None:

        super().__init__(model=model)

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunker(self, file_name:str, content:bytes) -> list:

        instance = Chunker(name=file_name, pdf=content, 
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
       
    


        

        


        