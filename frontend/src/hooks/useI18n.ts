import { create } from "zustand";
import { persist } from "zustand/middleware";
import { t, type Locale, type TranslationKey } from "../i18n";

interface I18nState {
  locale: Locale;
  setLocale: (locale: Locale) => void;
  t: (key: TranslationKey) => string;
}

export const useI18n = create<I18nState>()(
  persist(
    (set, get) => ({
      locale: "en",
      setLocale: (locale) => set({ locale }),
      t: (key) => t(get().locale, key),
    }),
    {
      name: "nlsql-locale",
    }
  )
);
