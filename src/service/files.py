from pathlib import Path
from src.database.module import QdrantOperation
from src.logs.logs import logger
import os

BASE_DIR = Path(__file__).resolve().parent.parent / "data"


class FilesService:

    def __init__(self, instance_docs:QdrantOperation)->None:

        self.docs = instance_docs

    #Salva o arquivo
    def upload(self, filename:str, data:bytes) -> dict:

        error_content = None
        status_code = 200

        try:

            EXTENSIONS = [".pdf", ".csv", ".md", ".txt"]

            is_valid = False
            for ext in EXTENSIONS:
                if str(filename).endswith(ext):
                    is_valid = True
                    break

            if not is_valid:
                return {
                    "status": False,
                    "error": "Invalid file",
                    "status_code": 409
                }

            logger.info(f"Uploading file {filename}...")

            path = BASE_DIR / filename
            path.write_bytes(data)

            logger.success(f"Uploaded file {filename} successfully")

            status = True

        except Exception as error:

            logger.error(f"upload: {error}")

            error_content = error
            status = False
            status_code = 501

        return {
            "status": status,
            "error": error_content,
            "status_code": status_code
        }

    #Pega os nomes dos arquivos
    def names(self) -> dict:

        error_content = None
        status_code = 200

        try:

            content = sorted(p.name for p in BASE_DIR.iterdir() if p.is_file())

        except Exception as error:

            logger.error(f"names: {error}")

            error_content = error
            content = None
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }

    #Le o arquivo
    def download(self, file:str, with_content:bool=False) -> dict:

        error_content = None
        status_code = 200

        try:

            path = BASE_DIR / file

            if not os.path.exists(path):
                return {
                    "content": None,
                    "error": f"{file} not found",
                    "status_code": 405
                }

            logger.info(f"Reading {file}...")

            medias = {
                ".pdf": "application/pdf",
                ".csv": "text/csv",
                ".md": "text/markdown",
                ".txt": "text/plain"
            }
            media = ""

            for ext in medias.keys():

                if ext in file:
                    media = medias[ext]

            content = {
                "path": path,
                "media": media,
                "data": path.read_bytes() if with_content else None
            }

            logger.success(f"Readed file {file}")

        except Exception as error:

            logger.error(f"download: {error}")

            error_content = error
            content = None
            status_code = 501

        return {
            "content": content,
            "error": error_content,
            "status_code": status_code
        }

    #Deleta o arquivo
    def drop(self, file:str) -> dict:

        error_content = None
        status_code = 200

        try:

            logger.info(f"droping {file}...")

            path = BASE_DIR / file

            if not os.path.exists(path):
                return {
                    "status": False,
                    "error": f"{file} not found",
                    "status_code": 405
                }

            os.remove(path)

            self.docs.delete(key="file_name", value=file)

            logger.success(f"droped {file}")

            status = True

        except Exception as error:

            logger.error(f"drop: {error}")

            error_content = error
            status = False
            status_code = 501

        return {
            "status": status,
            "error": error_content,
            "status_code": status_code
        }
