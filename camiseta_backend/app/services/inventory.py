from sqlalchemy.orm import Session

from app.models.inventory import ColorEnum, InventoryItem, SizeEnum


def get_inventory_item(
    db: Session,
    size: SizeEnum,
    color: ColorEnum,
) -> InventoryItem | None:
    """
    Busca no banco um item de estoque com o tamanho e a cor informados.
    Retorna o registro ou None se não encontrar.
    """
    return (
        db.query(InventoryItem)
        .filter(
            InventoryItem.size == size,
            InventoryItem.color == color,
        )
        .first()
    )


def has_stock(
    db: Session,
    size: SizeEnum,
    color: ColorEnum,
) -> bool:
    """
    Verifica se existe estoque (> 0) para o tamanho e a cor informados.
    """
    item = get_inventory_item(db, size=size, color=color)
    return bool(item and item.quantity > 0)


def set_stock(
    db: Session,
    size: SizeEnum,
    color: ColorEnum,
    quantity: int,
) -> InventoryItem:
    """
    Cria ou atualiza o estoque de uma combinação tamanho+cor.
    Útil para popular o banco ou ajustar estoque em testes.
    """
    item = get_inventory_item(db, size=size, color=color)

    if item is None:
        item = InventoryItem(
            size=size,
            color=color,
            quantity=quantity,
        )
        db.add(item)
    else:
        item.quantity = quantity

    db.commit()
    db.refresh(item)
    return item
