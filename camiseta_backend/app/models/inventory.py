import enum

from sqlalchemy import Column, Enum, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SizeEnum(str, enum.Enum):
    """
    Tamanhos possíveis de camiseta.
    """
    P = "P"
    M = "M"
    G = "G"


class ColorEnum(str, enum.Enum):
    """
    Cores possíveis de camiseta.
    """
    PRETA = "preta"
    BRANCA = "branca"


class InventoryItem(Base):
    """
    Representa um item de estoque de camiseta.

    Exemplo:
    - tamanho: M
    - cor: preta
    - quantity: 10 unidades
    """

    __tablename__ = "inventory_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    size: Mapped[SizeEnum] = mapped_column(
        Enum(SizeEnum),
        nullable=False,
        index=True,
    )
    color: Mapped[ColorEnum] = mapped_column(
        Enum(ColorEnum),
        nullable=False,
        index=True,
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
