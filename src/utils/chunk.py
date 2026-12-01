"Cria os chunks"
from langchain_text_splitters import RecursiveCharacterTextSplitter
import io
from pypdf import PdfReader
from src.logs import logger
from datetime import datetime, timezone
class Chunker:

    def __init__(self,name:str, pdf:bytes, size:int=400, overlap:int=60)->None:

        self.splitter = RecursiveCharacterTextSplitter(chunk_size=size, 
                                                       chunk_overlap=overlap, 
                                                       separators=[". ", " ", ""])
        self.reader = PdfReader(io.BytesIO(pdf))
        self.name = name
        self._read_()
        self._chunk_()


    def _read_(self) -> None:

        logger.info("Geting content...")
        self.content = []
        count = 1

        for page in self.reader.pages:

            data = {
                "file_name": self.name,
                "page": count,
                "content": page.extract_text(),
                "created_at": str(datetime.now(timezone.utc))
            }

            self.content.append(data)
            count +=1


    def _chunk_(self) -> None:

        docs = self.splitter.create_documents(
            [p["content"] for p in self.content],
            metadatas=[{"file_name": p["file_name"], "page": p["page"], "created_at":p["created_at"]}
                       for p in self.content]
        )

        self.chunks = [{"content": d.page_content, **d.metadata} for d in docs]

        

            







    

        


    
        


    
        