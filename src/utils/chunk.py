"Cria os chunks"
from langchain_text_splitters import RecursiveCharacterTextSplitter
import io
from pypdf import PdfReader
from src.logs.logs import logger
from datetime import datetime, timezone
class Chunker:

    def __init__(self,name:str, content:bytes, size:int, overlap:int)->None:

        self.splitter = RecursiveCharacterTextSplitter(chunk_size=size, 
                                                       chunk_overlap=overlap, 
                                                       separators=[". ", " ", ""])
        
        self.name = name
        self.content = content
        self._chunker_()

    def _read_pdf_(self) -> None:

        
        logger.info("Geting content...")

        reader = PdfReader(io.BytesIO(self.content))
        self.content = []
        count = 1

        for page in reader.pages:

            data = {
                "file_name": self.name,
                "page": count,
                "text": page.extract_text(),
                "created_at": str(datetime.now(timezone.utc))
            }

            self.content.append(data)
            count +=1

    def _read_file_(self) -> None:

        self.content = io.BytesIO(self.content)
        self.content = self.content.read().decode("utf-8")

    def _chunk_content_(self) -> None:

        docs = self.splitter.create_documents(
            [self.content],
            metadatas=[
                {
                    "file_name": self.name,
                    "created_at": str(datetime.now(timezone.utc))
                }
            ]

        )
        self.chunks = [{"content": d.page_content, **d.metadata} for d in docs]

    


    def _chunk_pdf_(self) -> None:

        docs = self.splitter.create_documents(
            [p["text"] for p in self.content],
            metadatas=[{"file_name": p["file_name"], "page": p["page"], "created_at":p["created_at"]}
                       for p in self.content]
        )

        self.chunks = [{"content": d.page_content, **d.metadata} for d in docs]

    def _chunker_(self) -> None:

        if ".pdf" in self.name:
            self._read_pdf_()
            self._chunk_pdf_()

        else:
            self._read_file_()
            self._chunk_content_()

        

            







    

        


    
        


    
        