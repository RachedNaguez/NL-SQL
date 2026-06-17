import { useEffect, useRef } from "react";
import { useChatStore } from "../hooks/useChat";
import { useI18n } from "../hooks/useI18n";
import { MessageBubble } from "./MessageBubble";
import { ChatInput } from "./ChatInput";
import { Table, BarChart3, TrendingUp, Zap } from "lucide-react";

const EXAMPLES_EN = [
  {
    icon: Table,
    text: "Show me all products",
    color: "text-blue-600 dark:text-blue-400",
  },
  {
    icon: TrendingUp,
    text: "Top 5 customers by revenue",
    color: "text-emerald-600 dark:text-emerald-400",
  },
  {
    icon: BarChart3,
    text: "Orders by status",
    color: "text-violet-600 dark:text-violet-400",
  },
];

const EXAMPLES_FR = [
  {
    icon: Table,
    text: "Affiche tous les produits",
    color: "text-blue-600 dark:text-blue-400",
  },
  {
    icon: TrendingUp,
    text: "Top 5 clients par revenu",
    color: "text-emerald-600 dark:text-emerald-400",
  },
  {
    icon: BarChart3,
    text: "Commandes par statut",
    color: "text-violet-600 dark:text-violet-400",
  },
];

export function ChatWindow() {
  const { messages, loading, error, sendMessage } = useChatStore();
  const { locale, t } = useI18n();
  const endRef = useRef<HTMLDivElement>(null);
  const examples = locale === "fr" ? EXAMPLES_FR : EXAMPLES_EN;

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full px-6 animate-fade-in">
            <div className="flex items-center gap-2 mb-6">
              <div className="w-10 h-10 bg-surface-2 border border-rule rounded-2xl flex items-center justify-center shadow-glow-sm">
                <Zap size={18} className="text-accent" />
              </div>
            </div>
            <h2 className="text-2xl font-bold tracking-tight mb-2">
              {t("chat.askAnything")}
            </h2>
            <p className="text-body-secondary text-sm text-center max-w-md leading-relaxed mb-10">
              {t("chat.askDesc")}
            </p>
            <div className="flex flex-col gap-2.5 w-full max-w-sm">
              {examples.map((ex, i) => (
                <button
                  key={ex.text}
                  onClick={() => sendMessage(ex.text)}
                  className="flex items-center gap-3 px-4 py-3 text-sm text-left text-body-secondary
                    bg-surface-1 border border-rule rounded-2xl shadow-glow-sm
                    hover:shadow-glow hover:border-rule-strong hover:text-body hover:scale-[1.01]
                    transition-all duration-200 group"
                  style={{ animationDelay: `${i * 60}ms` }}
                >
                  <div
                    className={`w-8 h-8 rounded-xl bg-surface-2 flex items-center justify-center ${ex.color} group-hover:scale-110 transition-transform`}
                  >
                    <ex.icon size={16} />
                  </div>
                  <span className="flex-1">{ex.text}</span>
                  <span className="text-body-tertiary text-xs opacity-0 group-hover:opacity-100 transition-opacity">
                    →
                  </span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="px-4 py-8 space-y-6 max-w-6xl mx-auto">
            {messages.map((msg, i) => (
              <MessageBubble key={i} message={msg} />
            ))}
            {loading && (
              <div className="flex items-center gap-3 pl-10 animate-fade-in">
                <div className="flex gap-1.5">
                  <span
                    className="w-1.5 h-1.5 bg-accent rounded-full animate-bounce"
                    style={{ animationDelay: "0ms" }}
                  />
                  <span
                    className="w-1.5 h-1.5 bg-accent rounded-full animate-bounce"
                    style={{ animationDelay: "100ms" }}
                  />
                  <span
                    className="w-1.5 h-1.5 bg-accent rounded-full animate-bounce"
                    style={{ animationDelay: "200ms" }}
                  />
                </div>
                <span className="text-xs text-body-tertiary">
                  {t("chat.thinking")}
                </span>
              </div>
            )}
            {error && (
              <div className="ml-10 text-sm text-red-700 bg-red-50 border border-red-200 rounded-2xl px-4 py-3 animate-slide-up dark:text-red-400 dark:bg-red-950 dark:border-red-900">
                {error}
              </div>
            )}
            <div ref={endRef} />
          </div>
        )}
      </div>
      <ChatInput />
    </div>
  );
}
