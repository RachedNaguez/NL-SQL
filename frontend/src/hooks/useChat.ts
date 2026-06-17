import { create } from "zustand";
import type { Message, Session } from "../types";
import {
  sendMessage as apiSendMessage,
  getSessions,
  getSession,
  deleteSession as apiDeleteSession,
  renameSession as apiRenameSession,
} from "../api/client";

interface ChatState {
  messages: Message[];
  sessionId: string | null;
  sessions: Session[];
  loading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  loadSessions: () => Promise<void>;
  loadSession: (id: string) => Promise<void>;
  deleteSession: (id: string) => Promise<void>;
  renameSession: (id: string, name: string) => Promise<void>;
  newChat: () => void;
  clearChat: () => void;
}

export const useChatStore = create<ChatState>()((set, get) => ({
  messages: [],
  sessionId: null,
  sessions: [],
  loading: false,
  error: null,

  sendMessage: async (content: string) => {
    const userMsg: Message = { role: "user", content };
    set((s) => ({ messages: [...s.messages, userMsg], loading: true, error: null }));

    try {
      const res = await apiSendMessage(content, get().sessionId);
      set((s) => ({
        messages: [...s.messages, res.message],
        sessionId: res.session_id,
        loading: false,
      }));
      get().loadSessions();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Failed to send message";
      set({ loading: false, error: msg });
    }
  },

  loadSessions: async () => {
    try {
      const sessions = await getSessions();
      set({ sessions });
    } catch {
      // silent
    }
  },

  loadSession: async (id: string) => {
    try {
      const data = await getSession(id);
      set({
        sessionId: data.id,
        messages: data.messages,
        error: null,
      });
    } catch {
      set({ error: "Failed to load session" });
    }
  },

  deleteSession: async (id: string) => {
    try {
      await apiDeleteSession(id);
      set((s) => ({
        sessions: s.sessions.filter((s) => s.id !== id),
      }));
      if (get().sessionId === id) {
        set({ messages: [], sessionId: null });
      }
    } catch {
      // silent
    }
  },

  renameSession: async (id: string, name: string) => {
    try {
      await apiRenameSession(id, name);
      set((s) => ({
        sessions: s.sessions.map((s) =>
          s.id === id ? { ...s, name, title: name || s.title } : s
        ),
      }));
    } catch {
      // silent
    }
  },

  newChat: () => set({ messages: [], sessionId: null, error: null }),
  clearChat: () => set({ messages: [], sessionId: null, error: null }),
}));
