"Cliente mcp usado pelos testes de mcp (servidor rodando na porta 9000: ancor --server mcp run)"
from src.mcp.client.manage import AncorMcpClient
from tests.common import MCP_URL, API_KEY

client = AncorMcpClient(url=MCP_URL, api_key=API_KEY)
