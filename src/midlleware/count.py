"Confere o rate limit e global rate limit"
from src.logs import logger 
import threading
from datetime import datetime, timezone, timedelta
class CountThread:

    def __init__(self, rate_limit:int, global_rate_limit:int)->None:

        self.rate_limit = rate_limit
        self.global_rate_limit = global_rate_limit
        self.lock = threading.Lock()
        self.global_now = {
            "exp": datetime.now(timezone.utc) + timedelta(minutes=1),
            "count": 0
        }
        self.limit_now = {}


    #Incrementa os contadores (chamar com o lock já adquirido)
    def count(self, instance:str) -> None:

        with self.lock:

            logger.info(f"Increment limit in {instance}...")

            now = datetime.now(timezone.utc)

            if self.global_now["exp"] <= now:
                self.global_now["exp"] = now + timedelta(minutes=1)
                self.global_now["count"] = 0

            self.global_now["count"] +=1

            current = self.limit_now.get(instance)

            if current is None or now > current["exp"]:
                count = 1
                exp = now + timedelta(minutes=1)

            else:
                count = current["count"]+1
                exp = current["exp"]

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


