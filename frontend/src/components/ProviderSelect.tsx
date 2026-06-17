import { useI18n } from "../hooks/useI18n";
import { Cpu } from "lucide-react";

const PROVIDERS = [
  { value: "openai", label: "OpenAI", model: "GPT-4o", dot: "bg-emerald-500" },
  { value: "claude", label: "Claude", model: "Sonnet", dot: "bg-blue-500" },
  { value: "gemini", label: "Gemini", model: "Flash", dot: "bg-violet-500" },
  { value: "groq", label: "Groq", model: "Llama", dot: "bg-orange-500" },
] as const;

export function ProviderSelect() {
  const { t } = useI18n();

  return (
    <div>
      <label className="block text-2xs font-medium text-body-tertiary mb-2 uppercase tracking-wider">
        {t("sidebar.model")}
      </label>
      <div className="relative">
        <Cpu size={12} className="absolute left-3 top-1/2 -translate-y-1/2 text-body-tertiary" />
        <select className="input-field text-xs cursor-pointer pl-8 pr-8 appearance-none">
          {PROVIDERS.map((p) => (
            <option key={p.value} value={p.value}>
              {p.label} · {p.model}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
