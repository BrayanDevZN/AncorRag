"tools de memory"
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.memory import MemoryService

app = FastMCP(name="Memory", lifespan=lifespan)


@app.tool(name="add_memory")
def add_memory(instance:str, content:str|list[str], ctx:Context) -> dict:
    """Save a text (or a list of texts) in the memory of an instance (e.g. a user or a session).

    Args:
        instance: Instance name.
        content: Text, or list of texts, to remember.

    Returns:
        {"status": True} if saved.
    """

    service = MemoryService(
        ctx.lifespan_context["memory"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.insert(instance, content)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return {"status": result["status"]}


@app.tool(name="query_memory")
def query_memory(question:str, instance:str|None=None, ctx:Context=None) -> dict|str:
    """Ask the memory: search the closest texts and, if an agent is configured, answer from them.

    Args:
        question: Question to search for.
        instance: Only search in this instance. Without it, searches in all of them.

    Returns:
        {"response": text, "score": float} ("response" only exists if an agent is configured),
        or "not found points" if no text passes the minimum score.
    """

    service = MemoryService(
        ctx.lifespan_context["memory"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.query(question, instance=instance)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return result["content"]


@app.tool(name="delete_memory")
def delete_memory(instance:str, ctx:Context) -> dict:
    """Delete all the memory of an instance.

    Args:
        instance: Instance name.

    Returns:
        {"status": True} if deleted.
    """

    service = MemoryService(
        ctx.lifespan_context["memory"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.delete(instance)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return {"status": result["status"]}
