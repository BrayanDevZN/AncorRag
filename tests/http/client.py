"Cliente http usado pelos testes de http (servidor rodando na porta 8000: ancor --server http run)"
from src.http.client.manage import AncorClient
from tests.common import HTTP_URL, API_KEY

client = AncorClient(url=HTTP_URL, api_key=API_KEY)
