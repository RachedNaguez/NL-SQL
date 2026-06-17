import { useEffect, useRef, useState } from "react";
import hljs from "highlight.js/lib/core";
import sql from "highlight.js/lib/languages/sql";
import { Copy, Check, Terminal } from "lucide-react";
import { useI18n } from "../hooks/useI18n";

hljs.registerLanguage("sql", sql);

export function SqlBlock({ sql: code }: { sql: string }) {
  const ref = useRef<HTMLElement>(null);
  const [copied, setCopied] = useState(false);
  const { t } = useI18n();

  useEffect(() => {
    if (ref.current) {
      ref.current.textContent = code;
      hljs.highlightElement(ref.current);
    }
  }, [code]);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="relative group rounded-2xl overflow-hidden border border-rule shadow-glow-sm">
      <div className="flex items-center justify-between px-4 py-2 bg-surface-2 border-b border-rule">
        <div className="flex items-center gap-2">
          <Terminal size={12} className="text-body-tertiary" />
          <span className="text-2xs font-mono font-medium text-body-tertiary uppercase tracking-wider">
            SQL
          </span>
        </div>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 text-2xs text-body-tertiary hover:text-body transition-colors px-2 py-1 rounded-lg hover:bg-surface-3"
        >
          {copied ? (
            <>
              <Check size={11} className="text-emerald-600 dark:text-emerald-400" />
              <span className="text-emerald-600 dark:text-emerald-400">{t("sql.copied")}</span>
            </>
          ) : (
            <>
              <Copy size={11} />
              <span>{t("sql.copy")}</span>
            </>
          )}
        </button>
      </div>
      <pre className="bg-code-bg p-4 overflow-x-auto">
        <code ref={ref} className="text-sm font-mono !text-code-fg leading-relaxed">
          {code}
        </code>
      </pre>
    </div>
  );
}
