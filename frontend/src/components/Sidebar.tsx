import { useEffect, useState, useRef } from "react";
import { useChatStore } from "../hooks/useChat";
import { useAuthStore } from "../hooks/useAuth";
import { useTheme } from "../hooks/useTheme";
import { useI18n } from "../hooks/useI18n";
import {
  Database, Trash2, LogOut, Shield, Moon, Sun,
  Plus, MessageSquare, MoreHorizontal, Pencil, X, Check,
} from "lucide-react";
import clsx from "clsx";

const ROLE_STYLE: Record<string, { light: string; dark: string }> = {
  admin: { light: "bg-red-50 text-red-700 border-red-200", dark: "dark:bg-red-950/50 dark:text-red-400 dark:border-red-900" },
  editor: { light: "bg-amber-50 text-amber-700 border-amber-200", dark: "dark:bg-amber-950/50 dark:text-amber-400 dark:border-amber-900" },
  analyst: { light: "bg-sky-50 text-sky-700 border-sky-200", dark: "dark:bg-sky-950/50 dark:text-sky-400 dark:border-sky-900" },
  viewer: { light: "bg-stone-100 text-stone-600 border-stone-200", dark: "dark:bg-stone-800/50 dark:text-stone-400 dark:border-stone-700" },
};

function SessionItem({
  session,
  isActive,
  onSelect,
  onDelete,
  onRename,
}: {
  session: { id: string; title: string; message_count: number };
  isActive: boolean;
  onSelect: () => void;
  onDelete: () => void;
  onRename: (name: string) => void;
}) {
  const [editing, setEditing] = useState(false);
  const [editName, setEditName] = useState(session.title);
  const [showMenu, setShowMenu] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (editing) inputRef.current?.focus();
  }, [editing]);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setShowMenu(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleRename = () => {
    if (editName.trim()) {
      onRename(editName.trim());
    }
    setEditing(false);
    setShowMenu(false);
  };

  if (editing) {
    return (
      <div className="flex items-center gap-1 px-3 py-2">
        <input
          ref={inputRef}
          value={editName}
          onChange={(e) => setEditName(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") handleRename();
            if (e.key === "Escape") setEditing(false);
          }}
          className="flex-1 bg-surface-0 border border-rule rounded-lg px-2 py-1 text-xs text-body focus:outline-none focus:border-rule-strong"
        />
        <button onClick={handleRename} className="icon-btn !p-1 text-emerald-600">
          <Check size={12} />
        </button>
        <button onClick={() => setEditing(false)} className="icon-btn !p-1">
          <X size={12} />
        </button>
      </div>
    );
  }

  return (
    <div
      className={clsx(
        "group flex items-center gap-2 px-3 py-2 rounded-xl cursor-pointer transition-all duration-150",
        isActive
          ? "bg-surface-2 text-body font-medium"
          : "text-body-secondary hover:bg-surface-2/60 hover:text-body"
      )}
      onClick={onSelect}
    >
      <MessageSquare size={13} className={clsx("shrink-0", isActive ? "text-accent" : "text-body-tertiary")} />
      <span className="flex-1 text-xs truncate">{session.title}</span>
      <span className="text-2xs text-body-tertiary tabular-nums">{session.message_count}</span>
      <div className="relative" ref={menuRef}>
        <button
          onClick={(e) => { e.stopPropagation(); setShowMenu(!showMenu); }}
          className="opacity-0 group-hover:opacity-100 icon-btn !p-1 transition-opacity"
        >
          <MoreHorizontal size={12} />
        </button>
        {showMenu && (
          <div className="absolute right-0 top-full mt-1 bg-surface-1 border border-rule rounded-xl shadow-glow-lg py-1 z-50 min-w-[120px] animate-scale-in">
            <button
              onClick={(e) => {
                e.stopPropagation();
                setEditing(true);
                setShowMenu(false);
              }}
              className="flex items-center gap-2 w-full px-3 py-2 text-xs text-body-secondary hover:bg-surface-2 hover:text-body transition-colors"
            >
              <Pencil size={11} />
              Rename
            </button>
            <button
              onClick={(e) => {
                e.stopPropagation();
                onDelete();
                setShowMenu(false);
              }}
              className="flex items-center gap-2 w-full px-3 py-2 text-xs text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950/50 transition-colors"
            >
              <Trash2 size={11} />
              Delete
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export function Sidebar() {
  const { sessions, sessionId, loadSessions, loadSession, deleteSession, renameSession, newChat } = useChatStore();
  const { user, logout } = useAuthStore();
  const { theme, toggleTheme } = useTheme();
  const { locale, setLocale, t } = useI18n();
  const roleStyle = ROLE_STYLE[user?.role || "viewer"];

  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  return (
    <aside className="w-72 bg-surface-1 border-r border-rule flex flex-col h-full">
      {/* Header */}
      <div className="px-5 py-4 border-b border-rule">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 bg-body rounded-lg flex items-center justify-center shadow-glow-sm">
            <Database size={15} className="text-body-inverse" />
          </div>
          <span className="font-semibold tracking-tight text-sm">NL-SQL</span>
          <div className="ml-auto flex items-center gap-0.5">
            <button onClick={toggleTheme} className="icon-btn" title="Toggle theme">
              {theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
            </button>
            <button
              onClick={() => setLocale(locale === "en" ? "fr" : "en")}
              className="icon-btn text-xs font-mono font-medium"
              title="Toggle language"
            >
              {t("lang.toggle")}
            </button>
          </div>
        </div>
      </div>

      {/* User */}
      {user && (
        <div className="px-5 py-3 border-b border-rule">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-surface-2 border border-rule flex items-center justify-center">
              <span className="text-xs font-semibold text-body-secondary">
                {user.username[0].toUpperCase()}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate">{user.username}</div>
              <div className={clsx(
                "inline-flex items-center gap-1 text-2xs font-medium px-2 py-0.5 rounded-full border mt-0.5",
                roleStyle.light,
                roleStyle.dark
              )}>
                <Shield size={8} />
                {t(`role.${user.role}`)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* New Chat */}
      <div className="px-4 py-3">
        <button onClick={newChat} className="btn-ghost text-xs font-medium">
          <Plus size={14} />
          New chat
        </button>
      </div>

      {/* Conversation History */}
      <div className="flex-1 overflow-y-auto px-3 space-y-0.5">
        {sessions.length === 0 ? (
          <div className="px-3 py-8 text-center">
            <MessageSquare size={20} className="mx-auto text-body-tertiary/40 mb-2" />
            <p className="text-2xs text-body-tertiary">No conversations yet</p>
          </div>
        ) : (
          sessions.map((s) => (
            <SessionItem
              key={s.id}
              session={s}
              isActive={s.id === sessionId}
              onSelect={() => loadSession(s.id)}
              onDelete={() => deleteSession(s.id)}
              onRename={(name) => renameSession(s.id, name)}
            />
          ))
        )}
      </div>

      {/* Actions */}
      <div className="px-4 py-3 border-t border-rule">
        <button onClick={logout} className="btn-ghost text-xs">
          <LogOut size={13} />
          {t("sidebar.signOut")}
        </button>
      </div>
    </aside>
  );
}
