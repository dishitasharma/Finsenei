
import { useState, useRef, useEffect } from "react";
import {
  Bot,
  Send,
  Sparkles,
  User,
  Trash2,
  TrendingUp,
  Wallet,
  PiggyBank,
  Lightbulb,
  LoaderCircle,
} from "lucide-react";
import {
  sendCopilotMessage,
  type CopilotChatMessage,
} from "../services/api";
import "./AICopilot.css";

interface DisplayMessage extends CopilotChatMessage {
  id: string;
  model?: string;
  tools_used?: string[];
}

const suggestions = [
  {
    icon: TrendingUp,
    title: "Analyze my spending",
    prompt: "Analyze my spending patterns and identify where I spend the most.",
  },
  {
    icon: Wallet,
    title: "How am I doing financially?",
    prompt: "Give me an overview of my financial health based on my transactions.",
  },
  {
    icon: PiggyBank,
    title: "How can I save more?",
    prompt: "Analyze my expenses and suggest practical ways I can save more money.",
  },
  {
    icon: Lightbulb,
    title: "Find unusual spending",
    prompt: "Identify any unusual or concerning patterns in my recent spending.",
  },
];

export default function AICopilot() {
  const [messages, setMessages] = useState<DisplayMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function handleSend(text?: string) {
    const message = (text ?? input).trim();

    if (!message || loading) return;

    if (message.length > 2000) {
      setError("Your message cannot exceed 2000 characters.");
      return;
    }

    setError("");
    setInput("");

    const userMessage: DisplayMessage = {
        id: crypto.randomUUID(),
        role: "user",
        content: message,
    };

    const history: CopilotChatMessage[] = messages.map(({ role, content }) => ({
      role,
      content,
    }));

    setMessages((previous) => [...previous, userMessage]);
    setLoading(true);

    try {
      const response = await sendCopilotMessage(message, history);

      const assistantMessage: DisplayMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        model: response.model,
        tools_used: response.tools_used,
      }; 

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  }

  function clearChat() {
    if (messages.length === 0) return;

    if (window.confirm("Clear this conversation?")) {
      setMessages([]);
      setError("");
    }
  }

  return (
    <div className="copilot-page">
      <div className="copilot-header">
        <div>
          <div className="copilot-title-row">
            <div className="copilot-title-icon">
              <Sparkles size={19} />
            </div>
            <div>
              <p className="eyebrow">YOUR PERSONAL FINANCIAL ASSISTANT</p>
              <h1>AI Copilot</h1>
            </div>
          </div>
          <p className="copilot-subtitle">
            Understand your money better with intelligent financial insights.
          </p>
        </div>

        <button
          className="copilot-clear-button"
          onClick={clearChat}
          disabled={messages.length === 0 || loading}
        >
          <Trash2 size={15} />
          Clear chat
        </button>
      </div>

      <div className="copilot-chat-container">
        <div className="copilot-messages">
          {messages.length === 0 ? (
            <div className="copilot-welcome">
              <div className="copilot-welcome-icon">
                <Bot size={32} />
                <span><Sparkles size={14} /></span>
              </div>

              <h2>What would you like to know about your finances?</h2>
              <p>
                Ask questions about your spending, savings, budgets and
                financial habits. I'll use your available financial data
                to help you make informed decisions.
              </p>

              <div className="copilot-suggestions">
                {suggestions.map((item) => {
                  const Icon = item.icon;

                  return (
                    <button
                      className="copilot-suggestion"
                      key={item.title}
                      onClick={() => handleSend(item.prompt)}
                      disabled={loading}
                    >
                      <Icon size={18} />
                      <span>{item.title}</span>
                      <Send size={13} className="suggestion-arrow" />
                    </button>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="copilot-message-list">
              {messages.map((message) => (
                <div
                  className={`copilot-message ${message.role}`}
                  key={message.id}
                >
                  <div className="copilot-avatar">
                    {message.role === "assistant" ? (
                      <Bot size={18} />
                    ) : (
                      <User size={18} />
                    )}
                  </div>

                  <div className="copilot-message-content">
                    <span className="copilot-sender">
                      {message.role === "assistant" ? "FinSensei AI" : "You"}
                    </span>

                    <div className="copilot-message-bubble">
                      {message.content}
                    </div>

                    {message.role === "assistant" && (
                      <div className="copilot-message-meta">
                        {message.model && (
                          <span>{message.model}</span>
                        )}
                        {message.tools_used &&
                          message.tools_used.length > 0 && (
                            <span>
                              Tools: {message.tools_used.join(", ")}
                            </span>
                          )}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="copilot-message assistant">
                  <div className="copilot-avatar">
                    <Bot size={18} />
                  </div>
                  <div className="copilot-message-content">
                    <span className="copilot-sender">FinSensei AI</span>
                    <div className="copilot-thinking">
                      <LoaderCircle size={15} className="copilot-spinner" />
                      Analyzing your finances...
                    </div>
                  </div>
                </div>
              )}
              <div ref={bottomRef} />
            </div>
          )}
        </div>

        {error && (
          <div className="copilot-error">
            {error}
            <button onClick={() => setError("")}>Dismiss</button>
          </div>
        )}

        <div className="copilot-input-area">
          <div className="copilot-input-wrapper">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Ask anything about your finances..."
              rows={1}
              maxLength={2000}
              disabled={loading}
            />

            <button
              className="copilot-send-button"
              onClick={() => handleSend()}
              disabled={!input.trim() || loading}
              title="Send message"
            >
              {loading ? (
                <LoaderCircle size={18} className="copilot-spinner" />
              ) : (
                <Send size={18} />
              )}
            </button>
          </div>

          <p className="copilot-input-hint">
            Press Enter to send · Shift + Enter for a new line
          </p>
        </div>
      </div>
    </div>
  );
}
