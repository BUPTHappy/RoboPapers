"use client";

import type { Lang } from "../lib/i18n";

type Props = {
  lang: Lang;
};

export default function LanguageSwitcher({ lang }: Props) {
  const setLang = (next: Lang) => {
    if (next === lang) return;
    document.cookie = `lang=${next}; path=/; max-age=31536000; samesite=lax`;
    window.location.reload();
  };

  return (
    <div className="lang-switcher" role="group" aria-label="Language switcher">
      <button
        type="button"
        className={`lang-btn ${lang === "en" ? "lang-btn-active" : ""}`}
        onClick={() => setLang("en")}
      >
        EN
      </button>
      <button
        type="button"
        className={`lang-btn ${lang === "zh" ? "lang-btn-active" : ""}`}
        onClick={() => setLang("zh")}
      >
        中文
      </button>
    </div>
  );
}

