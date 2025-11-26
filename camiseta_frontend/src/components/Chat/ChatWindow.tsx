import { useState } from "react";
import { sendChatMessage } from "../../services/api";
import MessageBubble from "./MessageBubble";
import MessageInput from "./MessageInput";

type Sender = "user" | "bot";

interface ChatMessage {
  id: number;
  sender: Sender;
  text: string;
  inStock?: boolean;
  size?: string | null;
  color?: string | null;
}

export default function ChatWindow() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 1,
      sender: "bot",
      text: "Oi! Eu sou o bot da loja de camisetas. Como posso te ajudar hoje?",
    },
  ]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSend() {
    const text = input.trim();
    if (!text || isSending) return;

    setError(null);

    // adiciona mensagem do cliente na tela
    const userMessage: ChatMessage = {
      id: Date.now(),
      sender: "user",
      text,
    };
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    setInput("");

    try {
      setIsSending(true);

      // chama o backend
      const response = await sendChatMessage({
        message: text,
        size: null,
        color: null,
      });

      // agora usamos SOMENTE a frase do bot vinda do backend
      const botText = response.reply;

      const botMessage: ChatMessage = {
        id: Date.now() + 1,
        sender: "bot",
        text: botText,
        inStock: response.in_stock,
        size: response.size,
        color: response.color,
      };

      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (err: unknown) {
      console.error(err);
      setError("Não consegui falar com o servidor. Tente novamente.");
    } finally {
      setIsSending(false);
    }
  }

  return (
    <div className="chat-container">
      <div className="chat-header">Loja de Camisetas - Chat Bot</div>

      <div className="chat-messages">
        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            sender={msg.sender}
            text={msg.text}
            inStock={msg.inStock}
          />
        ))}
      </div>

      {error && <div className="chat-error">{error}</div>}

      <MessageInput
        value={input}
        onChange={setInput}
        onSend={handleSend}
        disabled={isSending}
      />
    </div>
  );
}
