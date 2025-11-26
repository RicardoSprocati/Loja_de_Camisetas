from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings


# Cria o "engine", que é a conexão de baixo nível com o banco
engine = create_engine(
    settings.DATABASE_URL,
    # Para SQLite, esse parâmetro é necessário quando usado com múltiplas threads
    connect_args={"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {},
)


# Cria uma fábrica de sessões do SQLAlchemy
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)
