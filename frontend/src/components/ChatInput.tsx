import { useState, type KeyboardEvent, useRef, useEffect } from "react";
import { useChatStore } from "../hooks/useChat";
import { useI18n } from "../hooks/useI18n";
import { ArrowUp } from "lucide-react";

export function ChatInput() {
  const [input, setInput] = useState("");
  const { sendMessage, loading } = useChatStore();
  const { t } = useI18n();
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height =
        Math.min(textareaRef.current.scrollHeight, 120) + "px";
    }
  }, [input]);

  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || loading) return;
    sendMessage(trimmed);
    setInput("");
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-rule bg-surface-1">
      <div className="max-w-6xl mx-auto px-4 py-4">
        <div className="flex gap-2 items-end bg-surface-0 border border-rule rounded-2xl px-4 py-3 shadow-glow-sm focus-within:border-rule-strong focus-within:shadow-glow transition-all duration-200">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={t("input.placeholder")}
            rows={1}
            className="flex-1 bg-transparent text-sm text-body placeholder-body-tertiary resize-none focus:outline-none leading-relaxed"
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="w-8 h-8 flex items-center justify-center rounded-xl bg-body text-body-inverse
              shadow-glow-sm hover:shadow-glow disabled:opacity-20 disabled:cursor-not-allowed
              transition-all duration-200 shrink-0 active:scale-95"
          >
            <ArrowUp size={16} strokeWidth={2.5} />
          </button>
        </div>
        <p className="text-2xs text-body-tertiary mt-2 px-1">
          <kbd className="font-mono bg-surface-2 px-1.5 py-0.5 rounded-md text-body-tertiary border border-rule">
            Enter
          </kbd>{" "}
          to send ·{" "}
          <kbd className="font-mono bg-surface-2 px-1.5 py-0.5 rounded-md text-body-tertiary border border-rule">
            Shift+Enter
          </kbd>{" "}
          for new line
        </p>
      </div>
    </div>
  );
}
