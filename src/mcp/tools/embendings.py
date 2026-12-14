"tools de embendings"
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.context import Context
from src.mcp.lifespan import lifespan
from src.service.embendings import EmbendingsService

app = FastMCP(name="Embendings", lifespan=lifespan)


@app.tool(name="embendings")
def embendings(texts:list[str], ctx:Context) -> dict:
    """Generate the vectors of the texts.

    Args:
        texts: Texts to encode.

    Returns:
        {text: vector}. Repeated texts become a single key.
    """

    service = EmbendingsService(
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.generate(texts)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return result["content"]


@app.tool(name="similarity")
def similarity(text:str, check_text:str, ctx:Context) -> float:
    """Compare the cosine similarity between two texts.

    Args:
        text: First text.
        check_text: Text to compare with.

    Returns:
        A float, close to 1 means similar.
    """

    service = EmbendingsService(
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.cos(text, check_text)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return result["content"]


@app.tool(name="reranking")
def reranking(question:str, chunks:list[str], ctx:Context) -> list:
    """Rank chunks by how well they answer a question. Needs a reranking model configured.

    Args:
        question: Question used to rank the chunks.
        chunks: Chunks of text to rank.

    Returns:
        The ranked chunks with their scores.
    """

    service = EmbendingsService(
        ctx.lifespan_context["cache"],
        ctx.lifespan_context["instance_utils"]
    )

    result = service.rank(question, chunks)

    if result["error"] is not None:
        raise ToolError(f"{result['status_code']}: {result['error']}")

    return result["content"]
