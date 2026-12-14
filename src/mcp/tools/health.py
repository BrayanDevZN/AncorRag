"tools de health"
from fastmcp import FastMCP
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.health import HealthService

app = FastMCP(name="Health", lifespan=lifespan)


@app.tool(name="health")
def health(ctx:Context) -> dict:
    """Check if the api is healthy.

    Returns:
        {"status": True} if it is.
    """

    service = HealthService()

    return service.health()
