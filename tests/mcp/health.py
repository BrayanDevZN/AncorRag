"(mcp) Caso de uso: verificar se a api está no ar"
from tests.common import run, show
from tests.mcp.client import client


def test_health():

    result = client.health()

    show(result)

    assert result == {"status": True}


if __name__ == "__main__":
    run(test_health)
