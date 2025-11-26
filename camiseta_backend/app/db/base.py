from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base declarativa para todos os modelos do SQLAlchemy.

    Todos os arquivos de models (por exemplo, models.inventory, models.chat)
    vão herdar desta classe.
    """

    pass
