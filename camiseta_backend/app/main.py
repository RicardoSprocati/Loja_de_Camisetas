from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.api.v1.routes.chat import router as chat_router
from app.models.inventory import SizeEnum, ColorEnum
from app.services.inventory import set_stock


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Ciclo de vida da aplicação.

    Roda uma vez quando a API sobe (antes de atender)
    e, no final, fecha os recursos abertos.
    """
    # 1) Garante que as tabelas existem
    Base.metadata.create_all(bind=engine)

    # 2) Abre uma sessão com o banco para popular o estoque inicial
    db = SessionLocal()
    try:
        # CONFIG DO ESTOQUE INICIAL

        # P preta COM estoque
        set_stock(db, size=SizeEnum.P, color=ColorEnum.PRETA, quantity=10)
        # P branca SEM estoque
        set_stock(db, size=SizeEnum.P, color=ColorEnum.BRANCA, quantity=0)

        # M COM estoque
        set_stock(db, size=SizeEnum.M, color=ColorEnum.PRETA, quantity=10)
        set_stock(db, size=SizeEnum.M, color=ColorEnum.BRANCA, quantity=10)

        # G COM estoque
        set_stock(db, size=SizeEnum.G, color=ColorEnum.PRETA, quantity=10)
        set_stock(db, size=SizeEnum.G, color=ColorEnum.BRANCA, quantity=10)

        # API pronta para atender
        yield
    finally:
        # 3) Fecha a conexão com o banco quando a API for desligada
        db.close()


def create_app() -> FastAPI:
    """
    Cria e configura a aplicação FastAPI.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        version="0.1.0",
        lifespan=lifespan,
    )

    # ====== CORS: permite o frontend React acessar o backend ======

    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,        # de onde aceitamos requisições
        allow_credentials=True,
        allow_methods=["*"],          # quais métodos HTTP (GET, POST, etc.)
        allow_headers=["*"],          # quais headers (Content-Type, etc.)
    )

    # ===============================================================

    @app.get("/ping")
    def ping():
        return {"message": "pong from camiseta bot"}

    # Conecta as rotas do chat na aplicação
    app.include_router(chat_router)

    return app


# Instância da aplicação usada pelo Uvicorn
app = create_app()
