export const dynamic = "force-dynamic";

import { messages } from "../../lib/i18n";
import { getLang } from "../../lib/lang";

export default async function AboutPage() {
  const lang = await getLang();
  const m = messages[lang];
  return (
    <main className="container">
      <header className="header">
        <h1>{m.about.title}</h1>
        <p className="muted">{m.about.subtitle}</p>
      </header>
      <section className="card">
        <p>{m.about.body}</p>
      </section>
    </main>
  );
}

