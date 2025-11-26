from collections.abc import Generator

from sqlalchemy.orm import Session

from app.db.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Fornece uma sessão de banco de dados (db) para cada requisição.

    Abre a conexão no começo e garante que será fechada no final.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
