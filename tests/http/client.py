"Cliente http usado pelos testes de http (servidor rodando: ancor --server http run)"
from src.http.client.manage import AncorClient
from tests.common import URL, API_KEY

client = AncorClient(url=URL, api_key=API_KEY)
