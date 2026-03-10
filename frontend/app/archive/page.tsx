import ArchiveExplorer from "../../components/ArchiveExplorer";
import { getPapers } from "../../lib/api";

export const dynamic = "force-dynamic";

export default async function ArchivePage() {
  const data = await getPapers();

  return (
    <main className="container">
      <header className="header">
        <h1>Archive</h1>
        <p className="muted">Total papers: {data.total}</p>
      </header>
      <ArchiveExplorer papers={data.items} />
    </main>
  );
}

