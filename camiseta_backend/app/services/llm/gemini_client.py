import json

from google import genai

from app.core.config import settings


def _get_client():
    """
    Cria o client da Gemini.

    Se não tiver API key configurada, devolve None
    e o resto do código segue sem quebrar.
    """
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        print("[Gemini] GEMINI_API_KEY não configurada.")
        return None

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print("[Gemini] Erro ao criar client da Gemini:", repr(e))
        return None

    return client


def extract_size_and_color(message: str) -> dict[str, str | None]:
    """
    Usa a Gemini para tentar descobrir o tamanho (P/M/G)
    e a cor (preta/branca) a partir de um texto livre do cliente.

    Retorna sempre:
        {"size": <P|M|G|None>, "color": <preta|branca|None>}
    """
    client = _get_client()
    if client is None:
        return {"size": None, "color": None}

    prompt = f"""
Você é um atendente de uma loja de camisetas.

Sua tarefa é LER a mensagem do cliente e extrair:

- Tamanho da camiseta: "P", "M" ou "G".
- Cor da camiseta: "preta" ou "branca".

REGRAS MUITO IMPORTANTES (NÃO QUEBRE ISSO):
- NÃO invente valores. Nunca chute.
- Só use "P", "M" ou "G" se a mensagem indicar claramente o tamanho,
    por exemplo:
    - a letra aparece explicitamente: "camiseta P", "tamanho M", "G".
    - ou aparece algo como "pequena/pequeninha" (P),
    "média/medio/médio" (M),
    "grande/grandona/grandalhão" (G).
- Se o tamanho NÃO estiver claro, devolva exatamente: "size": null.

- Só use "preta" ou "branca" se a mensagem mencionar essas cores
    ou equivalentes ("camiseta preta", "camisa branca").
- Se o cliente mencionar QUALQUER OUTRA COR (vermelha, azul, verde etc.),
    NÃO troque por preta/branca. Nesse caso devolva "color": null.
- Se nenhuma cor aparecer, devolva "color": null.

- Responda APENAS com um JSON válido, sem texto extra, nesse formato exato:

{{
    "size": "M",
    "color": "preta"
}}

Agora analise a mensagem do cliente abaixo e responda nesse formato:

Mensagem:
---
{message}
---
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
    except Exception as e:
        print("[Gemini] Erro ao chamar a API:", repr(e))
        return {"size": None, "color": None}

    text = getattr(response, "text", None)
    if not text:
        print("[Gemini] Resposta sem .text:", response)
        return {"size": None, "color": None}

    text_stripped = text.strip()

    # 1ª tentativa: parse direto do texto
    try:
        data = json.loads(text_stripped)
    except Exception as e:
        print("[Gemini] Erro ao fazer parse do JSON direto:", repr(e))
        print("[Gemini] Tentando extrair somente o trecho entre { e } ...")

        # 2ª tentativa: recortar só o bloco { ... } (caso venha com ```json ... ```)
        start = text_stripped.find("{")
        end = text_stripped.rfind("}")
        if start != -1 and end != -1 and start < end:
            json_str = text_stripped[start : end + 1]
            try:
                data = json.loads(json_str)
            except Exception as e2:
                print("[Gemini] Erro ao fazer parse do JSON recortado:", repr(e2))
                print("[Gemini] Resposta bruta foi:", text_stripped)
                return {"size": None, "color": None}
        else:
            print("[Gemini] Não encontrei bloco {{ ... }} na resposta.")
            print("[Gemini] Resposta bruta foi:", text_stripped)
            return {"size": None, "color": None}

    size = data.get("size")
    color = data.get("color")

    # Normaliza e valida os valores
    if size not in ("P", "M", "G"):
        size = None
    if color not in ("preta", "branca"):
        color = None

    return {"size": size, "color": color}

