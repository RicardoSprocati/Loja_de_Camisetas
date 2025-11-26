import unicodedata

from sqlalchemy.orm import Session

from app.models.chat import ChatMessage
from app.models.inventory import ColorEnum, SizeEnum
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.inventory import has_stock
from app.services.llm.gemini_client import extract_size_and_color


def _normalize(text: str) -> str:
    """Remove acentos e deixa tudo minúsculo para facilitar busca de palavras-chave."""
    text_nfkd = unicodedata.normalize("NFKD", text)
    text_no_accents = "".join(ch for ch in text_nfkd if not unicodedata.combining(ch))
    return text_no_accents.lower()


def _is_smalltalk(text_norm: str) -> bool:
    """
    Retorna True se a mensagem parece ser só um "oi", "ola", etc.,
    sem falar de camiseta, tamanho ou cor.
    """
    keywords = (
        "camiseta",
        "camisa",
        "blusa",
        "tamanho",
        "cor",
        "preta",
        "preto",
        "branca",
        "branco",
        " p ",
        " m ",
        " g ",
    )
    return not any(kw in text_norm for kw in keywords)


def handle_chat_message(db: Session, data: ChatRequest) -> ChatResponse:
    """
    Função central do bot.

    Ela recebe a mensagem do cliente (ChatRequest),
    tenta entender tamanho/cor (com ou sem ajuda da Gemini),
    tenta reaproveitar tamanho/cor da última interação,
    decide o que responder (ChatResponse)
    e registra a conversa no banco (ChatMessage).
    """
    norm_msg = _normalize(data.message)

    # 0) Small talk: só um "oi", "boa tarde", etc.
    if _is_smalltalk(norm_msg):
        reply_text = (
            "Oi! Eu sou o bot da loja de camisetas. "
            "Posso te ajudar a escolher uma camiseta: "
            "me conta o tamanho (P, M ou G) e se prefere preta ou branca. 🙂"
        )

        chat_msg = ChatMessage(
            user_message=data.message,
            bot_message=reply_text,
            requested_size=None,
            requested_color=None,
            in_stock=False,
        )
        db.add(chat_msg)
        db.commit()
        db.refresh(chat_msg)

        return ChatResponse(
            reply=reply_text,
            size=None,
            color=None,
            in_stock=False,
        )

    # 1) Começamos com o que veio direto do frontend
    size: SizeEnum | None = data.size
    color: ColorEnum | None = data.color

    # 2) Se faltou tamanho ou cor, tentamos pedir ajuda para a Gemini
    if size is None or color is None:
        llm_result = extract_size_and_color(data.message)
        llm_size = llm_result.get("size")
        llm_color = llm_result.get("color")

        if size is None and llm_size is not None:
            size = SizeEnum(llm_size)

        if color is None and llm_color is not None:
            color = ColorEnum(llm_color)

    # 3) Se ainda estiver faltando informação, tentamos reaproveitar
    #    o que foi pedido na última mensagem salva no banco.
    if size is None or color is None:
        last_msg: ChatMessage | None = (
            db.query(ChatMessage)
            .order_by(ChatMessage.id.desc())
            .first()
        )

        if last_msg is not None:
            if size is None and last_msg.requested_size is not None:
                size = last_msg.requested_size
            if color is None and last_msg.requested_color is not None:
                color = last_msg.requested_color

    # 4) Depois de tentar Gemini + último pedido, ainda pode faltar info.
    #    Aqui vamos responder de forma mais "natural", dependendo do caso.
    if size is None or color is None:
        # falta tamanho E cor
        if size is None and color is None:
            reply_text = (
                "Legal, a gente trabalha com camisetas nas cores preta e branca. "
                "Me conta o tamanho (P, M ou G) e qual dessas cores você prefere. 😊"
            )
        # temos cor, falta tamanho
        elif size is None and color is not None:
            reply_text = (
                f"Boa escolha, camiseta {color.value}! "
                "Agora me diz o tamanho: P, M ou G?"
            )
        # temos tamanho, falta cor
        elif size is not None and color is None:
            reply_text = (
                f"Show, camiseta tamanho {size.value}! "
                "Você prefere na cor preta ou branca?"
            )
        else:
            # fallback teórico (não deve cair aqui)
            reply_text = (
                "Pra continuar, me conta o tamanho (P, M ou G) "
                "e a cor (preta ou branca) da camiseta. 😊"
            )

        in_stock = False

        chat_msg = ChatMessage(
            user_message=data.message,
            bot_message=reply_text,
            requested_size=size,
            requested_color=color,
            in_stock=in_stock,
        )
        db.add(chat_msg)
        db.commit()
        db.refresh(chat_msg)

        return ChatResponse(
            reply=reply_text,
            size=size,
            color=color,
            in_stock=in_stock,
        )

    # 5) Se já temos tamanho e cor (do frontend, da Gemini ou da última mensagem),
    #    verificamos o estoque
    in_stock = has_stock(db, size=size, color=color)

    if in_stock:
        reply_text = (
            f"Boa notícia! Temos camiseta {size.value} {color.value} em estoque. 😄"
        )
    else:
        reply_text = (
            f"Poxa... no momento estamos sem camiseta {size.value} {color.value}. 😕 "
            "No momento só trabalhamos com as cores preta e branca, "
            "mas posso te ajudar a escolher outra combinação de tamanho ou cor."
        )

    # 6) Guardamos a conversa no histórico
    chat_msg = ChatMessage(
        user_message=data.message,
        bot_message=reply_text,
        requested_size=size,
        requested_color=color,
        in_stock=in_stock,
    )
    db.add(chat_msg)
    db.commit()
    db.refresh(chat_msg)

    # 7) Devolvemos a resposta pronta para o frontend
    return ChatResponse(
        reply=reply_text,
        size=size,
        color=color,
        in_stock=in_stock,
    )
