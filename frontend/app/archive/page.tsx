import ArchiveExplorer from "../../components/ArchiveExplorer";
import { getPapers } from "../../lib/api";
import { messages } from "../../lib/i18n";
import { getLang } from "../../lib/lang";

export const dynamic = "force-dynamic";

export default async function ArchivePage() {
  const lang = await getLang();
  const m = messages[lang];
  const data = await getPapers();

  return (
    <main className="container">
      <header className="header">
        <h1>{m.archive.title}</h1>
        <p className="muted">
          {m.archive.total}: {data.total}
        </p>
      </header>
      <ArchiveExplorer papers={data.items} lang={lang} />
    </main>
  );
}

