"tools de documents"
import base64
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.documents import DocumentsService

app = FastMCP(name="Documents", lifespan=lifespan)


@app.tool(name="add_document")
def add_document(filename:str, content:str, is_base64:bool=False, ctx:Context=None) -> dict:
    """Read a file, split it into chunks and save it in the database.

    Args:
        filename: File name with extension (.pdf, .csv, .md or .txt).
        content: File content. Plain text, or base64 when is_base64 is True (use it for pdf).
        is_base64: Whether content is base64 encoded.

    Returns:
        {"status": True} if saved.
    """

    service = DocumentsService(
        ctx.lifespan_context["docs"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    data = base64.b64decode(content) if is_base64 else content.encode("utf-8")
    result = service.upload(filename, data)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return {"status": result["status"]}


@app.tool(name="add_document_from_storage")
def add_document_from_storage(filename:str, ctx:Context) -> dict:
    """Save in the database a file that is already stored on the server.

    Args:
        filename: Name of the stored file.

    Returns:
        {"status": True} if saved.
    """

    service = DocumentsService(
        ctx.lifespan_context["docs"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.upload_file(filename)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return {"status": result["status"]}


@app.tool(name="query_document")
def query_document(question:str, file:str|None=None, page:int|None=None, ctx:Context=None) -> dict|str:
    """Ask the documents: search the closest chunks and, if an agent is configured, answer from them.

    Args:
        question: Question to search for.
        file: Only search in this file.
        page: Only search in this page.

    Returns:
        {"response": text, "score": float} ("response" only exists if an agent is configured),
        or "not found points" if no chunk passes the minimum score.
    """

    service = DocumentsService(
        ctx.lifespan_context["docs"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.query(question, file, page)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return result["content"]


@app.tool(name="delete_document")
def delete_document(filename:str, ctx:Context) -> dict:
    """Delete from the database the chunks of a file (the stored file is kept).

    Args:
        filename: Name of the file.

    Returns:
        {"status": True} if deleted.
    """

    service = DocumentsService(
        ctx.lifespan_context["docs"],
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"],
        ctx.lifespan_context["instance_agent"]
    )

    result = service.delete(filename)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return {"status": result["status"]}
