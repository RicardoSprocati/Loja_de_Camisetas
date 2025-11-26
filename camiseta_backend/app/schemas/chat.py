from pydantic import BaseModel, Field

from app.models.inventory import SizeEnum, ColorEnum


class ChatRequest(BaseModel):
    """
    O que o frontend (React) manda para o backend
    quando o cliente envia uma mensagem no chat.
    """

    message: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Mensagem digitada pelo cliente.",
    )
    size: SizeEnum | None = Field(
        default=None,
        description="Tamanho pedido (P, M ou G), se o frontend já souber.",
    )
    color: ColorEnum | None = Field(
        default=None,
        description="Cor pedida (preta ou branca), se o frontend já souber.",
    )


class ChatResponse(BaseModel):
    """
    O que o backend devolve para o frontend
    depois de processar a mensagem.
    """

    reply: str = Field(
        ...,
        description="Resposta do bot para mostrar na tela.",
    )
    size: SizeEnum | None = Field(
        default=None,
        description="Tamanho que o sistema entendeu (P, M ou G).",
    )
    color: ColorEnum | None = Field(
        default=None,
        description="Cor que o sistema entendeu (preta ou branca).",
    )
    in_stock: bool = Field(
        ...,
        description="Se existe ou não estoque para essa combinação.",
    )
