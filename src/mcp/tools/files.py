"tools de files"
import base64
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.files import FilesService

app = FastMCP(name="Files", lifespan=lifespan)


@app.tool(name="upload_file")
def upload_file(filename:str, content:str, is_base64:bool=False, ctx:Context=None) -> dict:
    """Store a raw file (pdf, csv, md or txt) on the server.

    Args:
        filename: File name with extension (.pdf, .csv, .md or .txt).
        content: File content. Plain text, or base64 when is_base64 is True (use it for pdf).
        is_base64: Whether content is base64 encoded.

    Returns:
        {"status": True} if stored.
    """

    service = FilesService(
        ctx.lifespan_context["docs"]
    )

    data = base64.b64decode(content) if is_base64 else content.encode("utf-8")
    result = service.upload(filename, data)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return {"status": result["status"]}


@app.tool(name="download_file")
def download_file(file:str, ctx:Context) -> dict:
    """Read a stored file.

    Args:
        file: Name of the stored file.

    Returns:
        {"name": file name, "media": media type, "content": text (or base64 for pdf), "is_base64": bool}.
    """

    service = FilesService(
        ctx.lifespan_context["docs"]
    )

    result = service.download(file, True)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    content = result["content"]
    is_base64 = content["media"] == "application/pdf"
    data = base64.b64encode(content["data"]).decode() if is_base64 else content["data"].decode("utf-8")

    return {
        "name": content["path"].name,
        "media": content["media"],
        "content": data,
        "is_base64": is_base64
    }


@app.tool(name="file_names")
def file_names(ctx:Context) -> list[str]:
    """List the names of all stored files.

    Returns:
        List of file names.
    """

    service = FilesService(
        ctx.lifespan_context["docs"]
    )

    result = service.names()

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return result["content"]


@app.tool(name="delete_file")
def delete_file(file:str, ctx:Context) -> dict:
    """Delete a stored file and its chunks from the database.

    Args:
        file: Name of the stored file.

    Returns:
        {"status": True} if deleted.
    """

    service = FilesService(
        ctx.lifespan_context["docs"]
    )

    result = service.drop(file)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return {"status": result["status"]}
