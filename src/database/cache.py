"salva cache"
from src.logs.logs import logger 
from diskcache import Cache
from pathlib import Path
from typing import Any
from src.exceptions import CacheError
import threading

class CacheDb:

    def __init__(self, expires:int)->None:
        self.exp = expires
        self.BASE_DIR = Path(__file__).resolve().parent.parent / "data" / ".cache"
        self.instance = Cache(self.BASE_DIR)
        self.lock = threading.Lock()


    def set(self, key:str, value:Any) -> None:

        try:

            with self.lock:

                logger.info(f"Saving cache to key {key}...")

                self.instance.set(key=key, value=value, expire=self.exp)

                logger.success("Saveded successfully")

        except Exception as error:

            raise CacheError(error)

    def get(self, key:str) -> Any:

        try:

            with self.lock:

                logger.info(f"Geting key {key}...")

                data = self.instance.get(key=key)

                return data 
        except Exception as error:

            raise CacheError(error)

    def delete(self, key:str)  -> None:

        try:

            with self.lock:

                logger.info(f"Droping key {key}...")

                self.instance.delete(key=key)

                logger.success("Droped successfully")

                
        except Exception as error:

            raise CacheError(error)


    def clear(self) -> None:

        with self.lock:

            logger.info("droping all...")

            self.instance.clear()

            logger.success("Droped successfully")



    




