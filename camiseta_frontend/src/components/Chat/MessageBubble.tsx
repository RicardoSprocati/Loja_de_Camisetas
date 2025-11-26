// src/components/Chat/MessageBubble.tsx

type Sender = "user" | "bot";

interface MessageBubbleProps {
  sender: Sender;
  text: string;
  inStock?: boolean;
}

export default function MessageBubble({
  sender,
  text,
  inStock,
}: MessageBubbleProps) {
  const classes = [
    "chat-bubble",
    sender === "user" ? "user" : "bot",
  ];

  if (sender === "bot" && inStock === false) {
    classes.push("no-stock");
  }

  return <div className={classes.join(" ")}>{text}</div>;
}
