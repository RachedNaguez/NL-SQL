import { useState } from "react";
import { useAuthStore } from "../hooks/useAuth";
import { useI18n } from "../hooks/useI18n";
import { ArrowRight } from "lucide-react";

export function LoginPage() {
  const { login, error, loading } = useAuthStore();
  const { locale, setLocale, t } = useI18n();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (username.trim() && password) {
      login(username.trim(), password);
    }
  };

  return (
    <div className="min-h-screen bg-surface-0 flex">
      {/* Left: Form */}
      <div className="flex-1 flex items-center justify-center px-6">
        <div className="w-full max-w-sm">
          <div className="mb-12">
            <div className="flex items-center gap-3 mb-8">
              <div className="w-9 h-9 bg-body rounded-xl flex items-center justify-center shadow-glow-sm">
                <span className="text-body-inverse text-xs font-mono font-medium">
                  ⌘
                </span>
              </div>
              <span className="font-semibold tracking-tight text-xl">
                NL-SQL
              </span>
              <button
                onClick={() => setLocale(locale === "en" ? "fr" : "en")}
                className="ml-auto icon-btn text-xs font-mono"
                title="Toggle language"
              >
                {t("lang.toggle")}
              </button>
            </div>
            <h2 className="text-3xl font-bold tracking-tight">
              {t("auth.signIn")}
            </h2>
            <p className="text-body-secondary text-sm mt-2 leading-relaxed">
              {t("auth.signInDesc")}
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-xs font-medium text-body-secondary mb-2 uppercase tracking-wider">
                {t("auth.username")}
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="input-field"
                placeholder={t("auth.username.placeholder")}
                autoFocus
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-body-secondary mb-2 uppercase tracking-wider">
                {t("auth.password")}
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input-field"
                placeholder={t("auth.password.placeholder")}
              />
            </div>

            {error && (
              <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded-xl px-4 py-3 dark:text-red-400 dark:bg-red-950 dark:border-red-900 animate-slide-up">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !username.trim() || !password}
              className="btn-primary"
            >
              {loading ? (
                <span className="w-4 h-4 border-2 border-body-inverse/30 border-t-body-inverse rounded-full animate-spin" />
              ) : (
                <>
                  {t("auth.continue")}
                  <ArrowRight size={16} />
                </>
              )}
            </button>
          </form>
        </div>
      </div>

      {/* Right: Visual panel */}
      <div className="hidden lg:flex flex-1 bg-body items-center justify-center relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-[0.04]"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          }}
        />
        <div className="relative text-center px-16 max-w-md">
          <div className="text-body-inverse/[0.06] text-[140px] font-mono font-medium leading-none tracking-tighter select-none">
            SQL
          </div>
          <p className="text-body-inverse/30 text-base mt-6 leading-relaxed">
            Ask questions in plain English.
            <br />
            Get answers from your database.
          </p>
          <div className="mt-8 flex items-center justify-center gap-4 text-body-inverse/20 text-xs">
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-green-400/50" />
              OpenAI
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-blue-400/50" />
              Claude
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-purple-400/50" />
              Gemini
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-1.5 h-1.5 rounded-full bg-orange-400/50" />
              Groq
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
