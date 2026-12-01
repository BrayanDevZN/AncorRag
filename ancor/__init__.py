"Biblioteca pública do ancor: import ancor"
from src.client.manage import Manage
from src.exceptions import ClientAncorError

#Nome curto: ancor.Client(url=..., api_key=...)
Client = Manage

__all__ = ["Client", "Manage", "ClientAncorError"]
