"Caso de uso: verificar se a api está no ar"
from tests.common import client, run, show


def test_health():

    result = client.health()

    show(result)

    assert result == {"status": True}


if __name__ == "__main__":
    run(test_health)
