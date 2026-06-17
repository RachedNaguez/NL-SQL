import type { Message } from "../types";
import { SqlBlock } from "./SqlBlock";
import { ResultTable } from "./ResultTable";
import clsx from "clsx";

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <div className={clsx(
      "flex gap-3 animate-slide-up",
      isUser ? "justify-end" : "justify-start"
    )}>
      {!isUser && (
        <div className="w-8 h-8 bg-body rounded-xl flex items-center justify-center shrink-0 mt-1 shadow-glow-sm">
          <span className="text-body-inverse text-2xs font-mono font-bold">⌘</span>
        </div>
      )}

      <div
        className={clsx(
          "max-w-[85%]",
          isUser
            ? "bg-body text-body-inverse rounded-3xl rounded-br-lg px-5 py-3 shadow-glow"
            : "space-y-3"
        )}
      >
        {isUser ? (
          <p className="text-sm leading-relaxed">{message.content}</p>
        ) : (
          <>
            {message.error && (
              <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded-2xl px-4 py-3 dark:text-red-400 dark:bg-red-950 dark:border-red-900">
                {message.error}
              </div>
            )}
            {message.sql && <SqlBlock sql={message.sql} />}
            {message.columns && message.rows && (
              <ResultTable columns={message.columns} rows={message.rows} />
            )}
            {message.content && (
              <p className="text-sm text-body-secondary leading-relaxed">
                {message.content}
              </p>
            )}
          </>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-full bg-surface-2 border border-rule flex items-center justify-center shrink-0 mt-1">
          <span className="text-2xs font-semibold text-body-secondary">U</span>
        </div>
      )}
    </div>
  );
}
