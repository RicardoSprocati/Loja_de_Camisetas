import datetime as dt

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.inventory import SizeEnum, ColorEnum


class ChatMessage(Base):
    """
    Guarda o histórico de uma interação do cliente com o bot.
    """

    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # O que o cliente escreveu
    user_message: Mapped[str] = mapped_column(
        String(length=500),
        nullable=False,
    )

    # O que o bot respondeu
    bot_message: Mapped[str] = mapped_column(
        String(length=500),
        nullable=False,
    )

    # O tamanho que o cliente pediu (P, M ou G) - opcional
    requested_size: Mapped[SizeEnum | None] = mapped_column(
        Enum(SizeEnum),
        nullable=True,
    )

    # A cor que o cliente pediu (preta ou branca) - opcional
    requested_color: Mapped[ColorEnum | None] = mapped_column(
        Enum(ColorEnum),
        nullable=True,
    )

    # Se o sistema conseguiu atender o pedido com estoque ou não
    in_stock: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    # Quando essa conversa aconteceu
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: dt.datetime.now(dt.UTC),
    )
