import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.base import Base
from app.db.session import engine, SessionLocal


# Garante que as tabelas do banco existem antes dos testes rodarem
Base.metadata.create_all(bind=engine)


@pytest.fixture()
def db_session():
    """
    Entrega uma conexão com o banco para o teste usar
    e fecha essa conexão no final.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    """
    Cria um 'cliente de teste' para simular chamadas HTTP na API,
    como se fosse o frontend falando com o backend.
    """
    return TestClient(app)