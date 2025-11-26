const API_BASE_URL: string =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ||
  "http://localhost:8000";

export type ChatRequestPayload = {
  message: string;
  size?: "P" | "M" | "G" | null;
  color?: "preta" | "branca" | null;
};

export type ChatResponse = {
  reply: string;
  size: "P" | "M" | "G" | null;
  color: "preta" | "branca" | null;
  in_stock: boolean;
};

/**
 * Envia uma mensagem para o backend no endpoint /api/v1/chat.
 *
 * @param params Objeto com a mensagem e, opcionalmente, tamanho/cor.
 * @returns Resposta do backend no formato ChatResponse.
 */
export async function sendChatMessage({
  message,
  size = null,
  color = null,
}: ChatRequestPayload): Promise<ChatResponse> {
  const payload: ChatRequestPayload = {
    message,
    size,
    color,
  };

  const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorBody = await response.text();
    throw new Error(
      `Erro ao chamar a API: ${response.status} - ${
        errorBody || "sem detalhe"
      }`
    );
  }

  const data = (await response.json()) as ChatResponse;
  return data;
}
