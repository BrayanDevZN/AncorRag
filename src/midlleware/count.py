"Confere o rate limit e global rate limit"
from src.logs import logger 
import threading
from datetime import datetime, timezone, timedelta
class CountThread:

    def __init__(self, rate_limit:int=100, global_rate_limit:int=10000)->None:

        self.rate_limit = rate_limit
        self.global_rate_limit = global_rate_limit
        self.lock = threading.Lock()
        self.global_now = {
            "exp": datetime.now(timedelta.utc) + timedelta(minutes=1),
            "count": 0
        }
        self.limit_now = {}


    async def count(self, instance:str) -> None:

        logger.info(f"Increment limit in {instance}...")

        with self.lock:

            self.global_now["count"] +=1
            now = datetime.now(timezone.utc)

            if self.global_now["exp"] <= now:
                self.global_now["exp"] = now + timedelta(minutes=1)

            if not instance in self.limit_now.keys():
                count = 1
                exp =  now + timedelta(minutes=1)

            else:

                count = self.limit_now["count"]+1

                exp = now + timedelta(minutes=1) if now > self.limit_now["exp"] else self.limit_now["exp"]

            self.limit_now[instance] = {
                    "exp": exp,
                    "count": count

            }


        logger.success(f"{instance} incremented")

    async def get_instance(self, instance:str) -> str|None:

        with self.lock:
            now = datetime.now(timezone.utc)

            if self.global_now["count"] > self.global_rate_limit and not (now>self.global_now["exp"]):

                return "exceded global rate limit"


            
            if (instance in self.limit_now.keys() and not (now>self.limit_now[instance]["exp"]) and
                self.limit_now[instance]["count"]>self.rate_limit):

                return f"Exceded rate limit for instance {instance}"

            self.count(instance=instance)
            return None


