"Ponto de entrada do cliente: importa o client do ancor para o projeto usar."
from src.client.manage import Manage
from src.exceptions import ClientAncorError

#Nome curto: Client(url=..., api_key=...)
Client = Manage

__all__ = ["Client", "Manage", "ClientAncorError"]
