import type { TranslationKey } from "./en";

export const fr: Record<TranslationKey, string> = {
  // Auth
  "auth.signIn": "Connexion",
  "auth.signInDesc": "Entrez vos identifiants pour accéder au chat",
  "auth.username": "Nom d'utilisateur",
  "auth.username.placeholder": "Entrez votre nom d'utilisateur",
  "auth.password": "Mot de passe",
  "auth.password.placeholder": "Entrez votre mot de passe",
  "auth.continue": "Continuer",
  "auth.signing": "Connexion en cours...",
  "auth.defaultCreds": "Identifiants par défaut :",
  "auth.invalidCreds": "Identifiants invalides",
  "auth.accountDisabled": "Compte désactivé",

  // Sidebar
  "sidebar.model": "Modèle",
  "sidebar.database": "Base de données",
  "sidebar.messages": "messages",
  "sidebar.clearChat": "Effacer le chat",
  "sidebar.signOut": "Déconnexion",

  // Chat
  "chat.askAnything": "Posez une question à vos données",
  "chat.askDesc":
    "Tapez vos questions en langage naturel. Je génère le SQL et affiche les résultats.",
  "chat.thinking": "Réflexion...",
  "chat.noResults": "Aucun résultat",
  "chat.resultsCapped": "Résultats limités à 1 000 lignes",
  "chat.error": "Erreur",

  // Input
  "input.placeholder": "Posez une question...",
  "input.hint": "Entrée pour envoyer · Maj+Entrée pour un saut de ligne",

  // SQL
  "sql.copy": "Copier",
  "sql.copied": "Copié",

  // Roles
  "role.admin": "admin",
  "role.editor": "éditeur",
  "role.analyst": "analyste",
  "role.viewer": "lecteur",

  // Language
  "lang.toggle": "EN",
};
