export const en = {
  // Auth
  "auth.signIn": "Sign in",
  "auth.signInDesc": "Enter your credentials to access the chat",
  "auth.username": "Username",
  "auth.username.placeholder": "Enter your username",
  "auth.password": "Password",
  "auth.password.placeholder": "Enter your password",
  "auth.continue": "Continue",
  "auth.signing": "Signing in...",
  "auth.defaultCreds": "Default credentials:",
  "auth.invalidCreds": "Invalid credentials",
  "auth.accountDisabled": "Account disabled",

  // Sidebar
  "sidebar.model": "Model",
  "sidebar.database": "Database",
  "sidebar.messages": "messages",
  "sidebar.clearChat": "Clear chat",
  "sidebar.signOut": "Sign out",

  // Chat
  "chat.askAnything": "Ask your data anything",
  "chat.askDesc":
    "Type questions in plain English. I'll write the SQL and show you results.",
  "chat.thinking": "Thinking...",
  "chat.noResults": "No results",
  "chat.resultsCapped": "Results capped at 1,000 rows",
  "chat.error": "Error",

  // Input
  "input.placeholder": "Ask a question...",
  "input.hint": "Enter to send · Shift+Enter for new line",

  // SQL
  "sql.copy": "Copy",
  "sql.copied": "Copied",

  // Roles
  "role.admin": "admin",
  "role.editor": "editor",
  "role.analyst": "analyst",
  "role.viewer": "viewer",

  // Language
  "lang.toggle": "FR",
} as const;

export type TranslationKey = keyof typeof en;
