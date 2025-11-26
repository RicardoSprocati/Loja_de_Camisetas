from fastapi.testclient import TestClient


def test_ping(client: TestClient):
    """Verifica se a API está de pé e responde no /ping."""
    response = client.get("/ping")

    assert response.status_code == 200
    assert response.json() == {"message": "pong from camiseta bot"}


def test_chat_p_branca_sem_estoque(client: TestClient):
    """
    Pede camiseta P branca.
    NÃO tem no estoque.
    """
    payload = {
        "message": "Quero uma camiseta P branca",
        "size": "P",
        "color": "branca",
    }

    response = client.post("/api/v1/chat", json=payload)

    assert response.status_code == 200

    body = response.json()
    # Confere se o backend entendeu os campos
    assert body["size"] == "P"
    assert body["color"] == "branca"
    # O importante: NÃO tem estoque
    assert body["in_stock"] is False
    # Opcional: a mensagem deve indicar que não tem
    assert "sem camiseta" in body["reply"] or "sem" in body["reply"].lower()


def test_chat_p_preta_com_estoque(client: TestClient):
    """
    Pede camiseta P preta.
    Aqui esperamos que TENHA estoque.
    """
    payload = {
        "message": "Quero uma camiseta P preta",
        "size": "P",
        "color": "preta",
    }

    response = client.post("/api/v1/chat", json=payload)

    assert response.status_code == 200

    body = response.json()
    # Confere se o backend entendeu os campos
    assert body["size"] == "P"
    assert body["color"] == "preta"
    # O importante: TEM estoque
    assert body["in_stock"] is True
    # Opcional: a mensagem deve ser positiva
    assert "Boa notícia" in body["reply"] or "temos" in body["reply"].lower()
