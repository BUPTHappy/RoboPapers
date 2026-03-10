import Link from "next/link";

import TodayPaperCard from "../components/TodayPaperCard";
import { getTodayPaper } from "../lib/api";
import { messages } from "../lib/i18n";
import { getLang } from "../lib/lang";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const lang = await getLang();
  const m = messages[lang];
  const paper = await getTodayPaper();
  const todayText = new Intl.DateTimeFormat(lang === "zh" ? "zh-CN" : "en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric"
  }).format(new Date());

  return (
    <main className="container">
      <header className="header">
        <p className="section-title">{m.home.section}</p>
        <h1 className="headline">{m.home.headline}</h1>
        <p className="muted">{m.home.subtitle}</p>
        <p className="muted">
          {m.home.today}: {todayText}
        </p>
      </header>

      <TodayPaperCard paper={paper} lang={lang} />

      <Link className="inline-cta nav-link" href="/archive">
        <span className="dot dot-green" aria-hidden="true" />
        {m.home.viewArchive}
      </Link>
    </main>
  );
}

