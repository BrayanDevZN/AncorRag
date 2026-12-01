"Caso de uso: verificar se a api está no ar"
from tests.common import client, run, show


def test_health():

    response = client.health()

    show(response)

    assert response.status_code == 200
    assert response.json() == {"status": True}


if __name__ == "__main__":
    run(test_health)
