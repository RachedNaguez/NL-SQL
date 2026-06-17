import { create } from "zustand";
import type { User } from "../types";
import { login as apiLogin, getMe, logout as apiLogout } from "../api/client";

interface AuthState {
  user: User | null;
  loading: boolean;
  error: string | null;
  login: (username: string, password: string) => Promise<void>;
  checkAuth: () => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  loading: true,
  error: null,

  login: async (username, password) => {
    set({ loading: true, error: null });
    try {
      const res = await apiLogin(username, password);
      set({
        user: { id: res.user_id, username: res.username, role: res.role, is_active: true },
        loading: false,
      });
    } catch (err) {
      const msg =
        err instanceof Error ? err.message : "Login failed";
      set({ loading: false, error: msg });
    }
  },

  checkAuth: async () => {
    const token = localStorage.getItem("token");
    if (!token) {
      set({ loading: false });
      return;
    }
    try {
      const user = await getMe();
      set({ user, loading: false });
    } catch {
      localStorage.removeItem("token");
      set({ user: null, loading: false });
    }
  },

  logout: () => {
    apiLogout();
    set({ user: null });
  },
}));
