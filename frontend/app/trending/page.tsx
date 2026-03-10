export const dynamic = "force-dynamic";

import { messages } from "../../lib/i18n";
import { getLang } from "../../lib/lang";

export default async function TrendingPage() {
  const lang = await getLang();
  const m = messages[lang];
  return (
    <main className="container">
      <header className="header">
        <h1>{m.trending.title}</h1>
        <p className="muted">{m.trending.subtitle}</p>
      </header>
      <section className="card">
        <p>{m.trending.body}</p>
      </section>
    </main>
  );
}

