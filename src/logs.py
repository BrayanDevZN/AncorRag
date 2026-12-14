"objeto pra logs"
import logging
from WatchGuardian import WatchLogs
logger = WatchLogs()

#O WatchLogs deixa o logger raiz em INFO, então as bibliotecas (httpx, sentence_transformers,
#huggingface_hub, mcp...) também imprimem. Os logs do ancor continuam, só os de terceiros somem
logging.getLogger().setLevel(logging.ERROR)
