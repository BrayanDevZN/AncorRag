"Cliente mcp usado pelos testes de mcp (servidor rodando: ancor --server mcp run)"
from src.mcp.client.manage import AncorMcpClient
from tests.common import URL, API_KEY

client = AncorMcpClient(url=URL, api_key=API_KEY)
