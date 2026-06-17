import { Table, ArrowUpDown } from "lucide-react";
import { useI18n } from "../hooks/useI18n";

export function ResultTable({
  columns,
  rows,
}: {
  columns: string[];
  rows: unknown[][];
}) {
  const { t } = useI18n();

  if (rows.length === 0) {
    return (
      <div className="flex items-center gap-2 text-body-tertiary text-sm py-4 px-1">
        <Table size={14} />
        <span>{t("chat.noResults")}</span>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-rule overflow-hidden shadow-glow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-surface-2">
              {columns.map((col, i) => (
                <th
                  key={i}
                  className="px-4 py-2.5 text-left text-2xs font-semibold text-body-tertiary uppercase tracking-wider whitespace-nowrap"
                >
                  <span className="flex items-center gap-1">
                    {col}
                    <ArrowUpDown size={10} className="opacity-40" />
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, ri) => (
              <tr
                key={ri}
                className="border-t border-rule hover:bg-surface-2/50 transition-colors duration-75"
              >
                {row.map((cell, ci) => (
                  <td
                    key={ci}
                    className="px-4 py-2.5 text-body-secondary font-mono text-xs whitespace-nowrap"
                  >
                    {cell === null ? (
                      <span className="text-body-tertiary/50 italic">null</span>
                    ) : (
                      String(cell)
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length >= 1000 && (
        <div className="px-4 py-2 text-2xs text-body-tertiary border-t border-rule bg-surface-2">
          {t("chat.resultsCapped")}
        </div>
      )}
    </div>
  );
}
