"tools de category"
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.category import CategoryService

app = FastMCP(name="Category", lifespan=lifespan)


@app.tool(name="add_category")
def add_category(categorys:str|list[str], ctx:Context) -> dict:
    """Register a category (text) or a list of categories.

    Registering a category with an existing name replaces it.

    Args:
        categorys: Category name, or a list of category names.

    Returns:
        {"status": True} if registered.
    """

    service = CategoryService(
        ctx.lifespan_context["category"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.create_category(categorys)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return {"status": result["status"]}


@app.tool(name="query_category")
def query_category(text:str, ctx:Context) -> dict|None:
    """Classify a text into the closest category.

    Args:
        text: Text to be classified.

    Returns:
        {"category": name, "score": float}, or None if no category passes the minimum score.
    """

    service = CategoryService(
        ctx.lifespan_context["category"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.query(text)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return result["content"]


@app.tool(name="category_names")
def category_names(ctx:Context) -> list[str]:
    """List the names of all registered categories.

    Returns:
        List of category names.
    """

    service = CategoryService(
        ctx.lifespan_context["category"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.get_names()

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return result["content"]


@app.tool(name="delete_category")
def delete_category(category:str, ctx:Context) -> dict:
    """Delete a category.

    Args:
        category: Name of the category to delete.

    Returns:
        {"status": True} if deleted.
    """

    service = CategoryService(
        ctx.lifespan_context["category"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.delete(category)

    if result["error"] is not None:
        raise ToolError(str(result["error"]))

    return {"status": result["status"]}
