import axios from "axios";
import type { ChatResponse, Session, TokenResponse, User } from "../types";

const api = axios.create({ baseURL: "/api" });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("token");
      window.location.reload();
    }
    return Promise.reject(err);
  }
);

// ── Auth ───────────────────────────────────────────────────────

export async function login(
  username: string,
  password: string
): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/login", {
    username,
    password,
  });
  localStorage.setItem("token", data.access_token);
  return data;
}

export async function register(
  username: string,
  password: string,
  role: string = "viewer"
): Promise<User> {
  const { data } = await api.post<User>("/auth/register", {
    username,
    password,
    role,
  });
  return data;
}

export async function getMe(): Promise<User> {
  const { data } = await api.get<User>("/auth/me");
  return data;
}

export function logout() {
  localStorage.removeItem("token");
}

// ── Chat ───────────────────────────────────────────────────────

export async function sendMessage(
  message: string,
  sessionId?: string | null,
  dbUrl?: string | null
): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>("/chat", {
    message,
    session_id: sessionId,
    db_url: dbUrl,
  });
  return data;
}

export async function getSessions(): Promise<Session[]> {
  const { data } = await api.get("/sessions");
  return data.sessions;
}

export async function getSession(id: string) {
  const { data } = await api.get(`/sessions/${id}`);
  return data;
}

export async function deleteSession(id: string) {
  const { data } = await api.delete(`/sessions/${id}`);
  return data;
}

export async function renameSession(id: string, name: string) {
  const { data } = await api.patch(`/sessions/${id}`, { name });
  return data;
}

export async function connectDb(dbUrl: string) {
  const { data } = await api.post("/connect", { db_url: dbUrl });
  return data;
}

export async function getProviders() {
  const { data } = await api.get("/providers");
  return data.providers;
}
