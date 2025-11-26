from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_logic import handle_chat_message

router = APIRouter(
    prefix="/api/v1",
    tags=["chat"],
)


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(
    data: ChatRequest,
    db: Session = Depends(get_db),
):
    """
    Endpoint que recebe a mensagem do cliente,
    passa para o "cérebro" do bot e devolve a resposta.
    """
    return handle_chat_message(db=db, data=data)
