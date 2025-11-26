from sqlalchemy.orm import Session

from app.models.inventory import SizeEnum, ColorEnum
from app.schemas.chat import ChatRequest
from app.services.chat_logic import handle_chat_message
from app.services.inventory import set_stock


def test_handle_chat_message_pede_tamanho_e_cor_quando_faltam(db_session: Session):
    """
    Se o cliente não informar tamanho ou cor,
    o bot deve pedir essas informações.
    """
    data = ChatRequest(
        message="Oi, tudo bem?",
        size=None,
        color=None,
    )

    response = handle_chat_message(db=db_session, data=data)

    # Ele ainda não sabe tamanho/cor
    assert response.size is None
    assert response.color is None
    # Não dá pra dizer que tem estoque sem saber o que o cliente quer
    assert response.in_stock is False
    # A resposta deve pedir tamanho e cor
    assert "tamanho" in response.reply.lower()
    assert "cor" in response.reply.lower()


def test_handle_chat_message_com_estoque(db_session: Session):
    """
    Se tiver estoque para o tamanho+cor pedidos,
    o bot deve responder de forma positiva.
    """
    # Garante o cenário: M preta COM estoque
    set_stock(
        db_session,
        size=SizeEnum.M,
        color=ColorEnum.PRETA,
        quantity=5,
    )

    data = ChatRequest(
        message="Quero camiseta M preta",
        size=SizeEnum.M,
        color=ColorEnum.PRETA,
    )

    response = handle_chat_message(db=db_session, data=data)

    assert response.size == SizeEnum.M
    assert response.color == ColorEnum.PRETA
    assert response.in_stock is True
    # A resposta deve indicar algo positivo (temos em estoque)
    assert "boa notícia" in response.reply.lower() or "temos" in response.reply.lower()


def test_handle_chat_message_sem_estoque(db_session: Session):
    """
    Se NÃO tiver estoque para o tamanho+cor pedidos,
    o bot deve responder de forma negativa.
    """
    # Garante o cenário: P branca SEM estoque
    set_stock(
        db_session,
        size=SizeEnum.P,
        color=ColorEnum.BRANCA,
        quantity=0,
    )

    data = ChatRequest(
        message="Quero camiseta P branca",
        size=SizeEnum.P,
        color=ColorEnum.BRANCA,
    )

    response = handle_chat_message(db=db_session, data=data)

    assert response.size == SizeEnum.P
    assert response.color == ColorEnum.BRANCA
    assert response.in_stock is False
    # A resposta deve indicar falta de estoque
    assert "sem camiseta" in response.reply.lower() or "sem" in response.reply.lower()
