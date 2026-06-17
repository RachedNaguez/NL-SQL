export interface Message {
  role: "user" | "assistant";
  content: string;
  sql?: string;
  columns?: string[];
  rows?: unknown[][];
  error?: string;
}

export interface ChatResponse {
  session_id: string;
  message: Message;
}

export interface Session {
  id: string;
  name: string;
  title: string;
  message_count: number;
}

export type Provider = "openai" | "claude" | "gemini" | "groq";

export type Role = "viewer" | "analyst" | "editor" | "admin";

export interface User {
  id: string;
  username: string;
  role: Role;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  username: string;
  role: Role;
}
