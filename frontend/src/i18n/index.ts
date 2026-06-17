import { en, type TranslationKey } from "./en";
import { fr } from "./fr";

export type Locale = "en" | "fr";

const translations: Record<Locale, Record<TranslationKey, string>> = {
  en,
  fr,
};

export function t(locale: Locale, key: TranslationKey): string {
  return translations[locale][key] || translations.en[key] || key;
}

export type { TranslationKey };
