import { useEffect } from "react";
import { useAuthStore } from "./hooks/useAuth";
import { useTheme } from "./hooks/useTheme";
import { LoginPage } from "./components/LoginPage";
import { Sidebar } from "./components/Sidebar";
import { ChatWindow } from "./components/ChatWindow";

export default function App() {
  const { user, loading, checkAuth } = useAuthStore();
  const { theme } = useTheme();

  useEffect(() => {
    checkAuth();
  }, [checkAuth]);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
  }, [theme]);

  if (loading) {
    return (
      <div className="min-h-screen bg-surface-0 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-10 h-10 bg-body rounded-xl flex items-center justify-center shadow-glow">
            <span className="text-body-inverse text-xs font-mono font-medium">⌘</span>
          </div>
          <div className="flex gap-1.5">
            <span className="w-1.5 h-1.5 bg-body-tertiary rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
            <span className="w-1.5 h-1.5 bg-body-tertiary rounded-full animate-bounce" style={{ animationDelay: "100ms" }} />
            <span className="w-1.5 h-1.5 bg-body-tertiary rounded-full animate-bounce" style={{ animationDelay: "200ms" }} />
          </div>
        </div>
      </div>
    );
  }

  if (!user) {
    return <LoginPage />;
  }

  return (
    <div className="flex h-screen bg-surface-0 text-body">
      <Sidebar />
      <main className="flex-1 flex flex-col min-w-0">
        <ChatWindow />
      </main>
    </div>
  );
}
